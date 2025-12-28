from langchain.agents.agent_types import AgentType
from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent
from langchain.agents import initialize_agent, AgentType
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langchain.tools import Tool
import pandas as pd
import re

x = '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'
fires_df = pd.read_csv('https://firms.modaps.eosdis.nasa.gov/content/notebooks/sample_viirs_snpp_071223.csv')
counties_df = pd.read_csv("county.csv")

llm = ChatOpenAI(api_key=x,temperature=0)
def fires_within_bounding_box(county_name: str) -> str:
    """Return number of fires inside the bounding box of a county."""
    row = counties_df[counties_df['name'].str.lower() == county_name.lower()]
    if row.empty:
        return f"No county named '{county_name}' found."
    
    min_lat, max_lat = row.iloc[0]['min_lat'], row.iloc[0]['max_lat']
    min_lon, max_lon = row.iloc[0]['min_lon'], row.iloc[0]['max_lon']
    
    filtered = fires_df[
        (fires_df['latitude'] >= min_lat) &
        (fires_df['latitude'] <= max_lat) &
        (fires_df['longitude'] >= min_lon) &
        (fires_df['longitude'] <= max_lon)
    ]
    
    return f"{len(filtered)} fires occurred in {county_name} based on bounding box."


@tool
def fires_within_county(county_name: str) -> str:
    """Return the number of fires within the bounding box of a county."""
    return fires_within_bounding_box(county_name)

@tool
def fires_in_date_range(query: str) -> str:
    """Return number of fires between two dates (YYYY-MM-DD)."""
    match = re.search(r"start_date:\s*(\d{4}-\d{2}-\d{2}).*end_date:\s*(\d{4}-\d{2}-\d{2})", query, re.IGNORECASE)
    start_date, end_date = match.groups()
    filtered = fires_df[
        (fires_df['date'] >= start_date) &
        (fires_df['date'] <= end_date)
    ]
    return f"{len(filtered)} fires occurred between {start_date} and {end_date}."

@tool
def fires_per_county() -> str:
    """Return number of fires in each county based on bounding box."""
    results = []
    for _, row in counties_df.iterrows():
        name = row['name']
        min_lat, max_lat = row['min_lat'], row['max_lat']
        min_lon, max_lon = row['min_lon'], row['max_lon']
        filtered = fires_df[
            (fires_df['latitude'] >= min_lat) &
            (fires_df['latitude'] <= max_lat) &
            (fires_df['longitude'] >= min_lon) &
            (fires_df['longitude'] <= max_lon)
        ]
        results.append(f"{name}: {len(filtered)} fires")
    return "\n".join(results)




# Add to agent
tools = [Tool.from_function(
    fires_within_county,
    name="fires_within_county",
    description="Return the number of fires within the bounding box of a county."
), Tool.from_function(
    fires_in_date_range,
    name="fires_in_date_range",
    description="Return number of fires between two dates (YYYY-MM-DD)."
), Tool.from_function(
    fires_per_county,
    name="fires_per_county",
    description="Return number of fires in each county based on bounding box."
)]


agent = initialize_agent(
    tools,
    llm,
    agent=AgentType.OPENAI_FUNCTIONS,
    verbose=True
)

print(agent.run("How many fires occurred in Alameda?"))
print(agent.run("Show me number of fires in each county"))