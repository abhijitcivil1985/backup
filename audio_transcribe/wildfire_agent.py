import requests
from shapely.geometry import shape, Point
from dateutil import parser as dateparser
from datetime import datetime, timedelta, timezone
from math import radians, sin, cos, sqrt, atan2
from langchain.tools import BaseTool
from langchain.agents import initialize_agent, AgentType
from langchain.llms import OpenAI


# -----------------------------------------------------
# GEO / TIME UTILITIES
# -----------------------------------------------------

def haversine(lat1, lon1, lat2, lon2):
    """Compute distance in km between two lat/lon points."""
    R = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    return 2 * R * atan2(sqrt(a), sqrt(1-a))


# -----------------------------------------------------
# CAL FIRE INCIDENTS (Public JSON feed)
# -----------------------------------------------------

def fetch_calfire_incidents_geojson():
    """
    Fetch the latest Cal FIRE incident data.
    The Cal FIRE site hosts live GeoJSON at:
    https://www.fire.ca.gov/umbraco/Api/IncidentApi/GeoJson
    """
    url = "https://incidents.fire.ca.gov/umbraco/api/IncidentApi/GeoJsonList?inactive=true"
    resp = requests.get(url, timeout=20)
    resp.raise_for_status()
    return resp.json()


def filter_calfire_incidents_by_location(lat, lon, radius_km=10, recent_days=60):
    gj = fetch_calfire_incidents_geojson()
    pt = Point(lon, lat)
    results = []
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=recent_days)

    for feat in gj.get("features", []):
        props = feat.get("properties", {})
        geom = feat.get("geometry")
        if geom is None:
            continue
        try:
            shp = shape(geom)
            # If incident geometry is a Point, create an approximate buffer (degrees) so .contains() works.
            if shp.geom_type == "Point":
                deg_buffer = radius_km / 111.0  # ~111 km per degree latitude
                poly = shp.buffer(deg_buffer)
            else:
                poly = shp
        except Exception:
            continue

        # Parse start date
        start = None
        if "Started" in props:
            try:
                start = dateparser.parse(props["Started"])
            except Exception:
                start = None

        if start and start < cutoff:
            continue

        # containment or proximity
        if poly.contains(pt) or haversine(lat, lon, poly.centroid.y, poly.centroid.x) <= radius_km:
            results.append({
                "source": "CalFire_API",
                "properties": props,
                "geometry": poly
            })
    return results


# -----------------------------------------------------
# CAL FIRE ARCGIS PERIMETERS
# -----------------------------------------------------

def query_cal_fire_perimeters(lat, lon, radius_m=10000):
    """
    Query the California state GIS ArcGIS REST Wildfire Perimeter layer
    for perimeters intersecting a given location.
    """
    base = "https://services.gis.ca.gov/arcgis/rest/services/Environment/Wildfires/MapServer/0/query"
    params = {
        "f": "json",
        "where": "1=1",
        "geometry": f"{lon},{lat}",
        "geometryType": "esriGeometryPoint",
        "inSR": 4326,
        "spatialRel": "esriSpatialRelIntersects",
        "distance": radius_m,
        "units": "esriSRUnit_Meter",
        "outFields": "*",
        "outSR": 4326
    }
    resp = requests.get(base, params=params, timeout=15)
    resp.raise_for_status()
    js = resp.json()
    out = []
    for feat in js.get("features", []):
        attrs = feat.get("attributes", {})
        geom = feat.get("geometry")
        try:
            poly = shape(geom)
        except Exception:
            poly = None
        out.append({
            "source": "CalFire_ArcGIS",
            "attributes": attrs,
            "geometry": poly
        })
    return out


# -----------------------------------------------------
# NWS ALERTS
# -----------------------------------------------------

def query_nws_alerts(lat, lon):
    url = f"https://api.weather.gov/alerts/active?point={lat},{lon}"
    headers = {"User-Agent": "wildfire-agent (example@example.com)"}
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()
    js = resp.json()
    out = []
    for feat in js.get("features", []):
        p = feat.get("properties", {})
        onset = p.get("onset") or p.get("sent")
        t = dateparser.parse(onset) if onset else None
        geom = feat.get("geometry")
        out.append({
            "source": "NWS",
            "geometry": geom,
            "time": t,
            "properties": p
        })
    return out


# -----------------------------------------------------
# MERGING LOGIC
# -----------------------------------------------------

def merge_alerts(nws_list, calfire_list, calfire_api_list, radius_km=10):
    merged = []
    def make_ev():
        return {"sources": set(), "geometry": None, "times": [], "attributes": {}}

    # Add CalFire API
    for c in calfire_api_list:
        ev = make_ev()
        ev["sources"].add("CalFire_API")
        ev["geometry"] = c["geometry"]
        ev["attributes"].update(c["properties"])
        if "Started" in c["properties"]:
            try:
                ev["times"].append(dateparser.parse(c["properties"]["Started"]))
            except:
                pass
        merged.append(ev)

    # Add CalFire ArcGIS
    for c in calfire_list:
        ev = make_ev()
        ev["sources"].add("CalFire_ArcGIS")
        ev["geometry"] = c["geometry"]
        ev["attributes"] = c["attributes"]
        merged.append(ev)

    # Merge NWS
    for nws in nws_list:
        pt = None
        if nws.get("geometry"):
            try:
                shp = shape(nws["geometry"])
                pt = shp.centroid
            except Exception:
                pt = None
        if pt:
            matched = False
            for ev in merged:
                if ev["geometry"] and ev["geometry"].contains(pt):
                    ev["sources"].add("NWS")
                    ev["times"].append(nws["time"])
                    matched = True
                    break
            if not matched:
                ev2 = make_ev()
                ev2["sources"].add("NWS")
                ev2["times"].append(nws["time"])
                merged.append(ev2)

    final = []
    for ev in merged:
        tmin = min(ev["times"]) if ev["times"] else None
        tmax = max(ev["times"]) if ev["times"] else None
        final.append({
            "sources": list(ev["sources"]),
            "geometry": ev["geometry"],
            "time_range": (tmin, tmax),
            "attributes": ev["attributes"]
        })
    return final


# -----------------------------------------------------
# WRAPPER FUNCTION
# -----------------------------------------------------

def check_wildfire_alerts(lat, lon):
    #nws = query_nws_alerts(lat, lon)
    nws= []
    calfire_arcgis = query_cal_fire_perimeters(lat, lon)
    calfire_api = filter_calfire_incidents_by_location(lat, lon)
    merged = merge_alerts(nws, calfire_arcgis, calfire_api)
    return merged


# -----------------------------------------------------
# LANGCHAIN AGENT TOOL
# -----------------------------------------------------

class WildfireTool(BaseTool):
    name: str = "wildfire_alert"
    description: str = (
        "Check wildfire alerts near a given location. "
        "Input format: 'lat,lon'"
    )

    def _run(self, query: str):
        lat, lon = [float(x) for x in query.split(",")]
        events = check_wildfire_alerts(lat, lon)
        lines = []
        for ev in events:
            sources = ", ".join(ev["sources"])
            time0, time1 = ev["time_range"]
            incident_name = ev["attributes"].get("Name") or ev["attributes"].get("IncidentName")
            lines.append(f"{incident_name or 'Unknown'} | Sources: {sources} | Time: {time0} to {time1}")
        return "\n".join(lines)

    async def _arun(self, query: str):
        return self._run(query)


def create_agent():
    tool = WildfireTool()
    llm =  OpenAI(api_key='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',
             model="gpt-4o-mini")
    agent = initialize_agent([tool], llm, agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION)
    return agent


if __name__ == "__main__":
    agent = create_agent()
    resp = agent.run("Check wildfire near  41.54121,-123.539009")
    print(resp)
