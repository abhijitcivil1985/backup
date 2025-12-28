

'''
Solano Fire - County, Fairfield, Suisun City & Vacaville City ---32738
Dispatch LNU, MRN, Napa, Lake --39444
San Luis Obispo County Fire ---43009
CalFire BTU, Chico Fire, USFS LNF, USFS PNF  Butte (County) -- 41737
'''
from openai import OpenAI
from pydub import AudioSegment
from pydub.utils import make_chunks
from langchain_openai import ChatOpenAI
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
import pydub
import whisper
import json
import ast
import re
import os
from arcgis.gis import GIS
from arcgis.features import Feature
from arcgis.geometry import Point
from arcgis.features import FeatureLayer, FeatureSet
from arcgis.geocoding import geocode
import warnings

# Suppress all warnings
warnings.filterwarnings("ignore")



client = OpenAI(api_key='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')
llm =  ChatOpenAI(api_key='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',
             model="gpt-4o-mini")
'''
with warnings.catch_warnings():
    warnings.filterwarnings("ignore", message="Setting `verify_cert` to False is a security risk, use at your own risk.")
    con = GIS(url='https://tcscsr.maps.arcgis.com/', username='abhijit12_TCS', password='Bubaiabh@03', verify_cert=False)
'''
#audio_file= open("C:/Users/abhij/Downloads/202410181420-430823-32738.mp3", "rb")

# Load the audio file

# Split the audio file into smaller chunks
def split_audio(audio_path, chunk_duration=60000): # 60000ms = 1 minute
    audio = AudioSegment.from_file(audio_path)
    chunks = []
    start = 0
    end = chunk_duration
    i = 0
    while start < len(audio):
        chunk = audio[start:end]
        chunk_name = f"chunk_{i}.wav"
        chunk.export(chunk_name, format="wav")
        chunks.append(chunk_name)
        start += chunk_duration
        end += chunk_duration
        i += 1
    return chunks

# Transcribe each chunk and concatenate the results
def transcribe_audio_chunks(audio_path, model_name="base"):
    model = whisper.load_model(model_name)
    chunks = split_audio(audio_path)
    full_text = ""
    for chunk_file in chunks:
        audio = whisper.load_audio(chunk_file)
        if audio is None:
            raise ValueError(f"Failed to load audio chunk: {chunk_file}")
        result = model.transcribe(audio)
        full_text += result["text"] + " "
        os.remove(chunk_file)  # Remove the chunk file after transcription
    return full_text
    


#text_fire = "Station 90, Vegetation Fires, Goularty. Goularty. Engine 3466, medic engine 5792, fall victim with a head injury, Oak Terrace, Mobile Home Park, 1226 Main Street, 1226 Main. Command 7, TAC, Calcore 1224. Engine 3466, fall victim with a head injury, Oak Terrace, Mobile Home Park, 1226 Main. Command 7, TAC, Calcore 1224. Battalion 3412, AirTac 340, Tanker 74, Tanker 75, Copter 527, HeliTanker 71, Charlie Hotel. Engine 3471, Engine 3469, Engine 3470, Engine 3465, Engine 3483, CMC, transport dozer 3440, transport dozer 3441. Crested 2, Water Tender 21, Vegetation Fire, at the Slosa shooting range, 3270 Goularty Road, 3270 Goularty, Crested 2, Water Tender 21, Vegetation Fire, at the Slosa shooting range, 3270 Goularty, Crested 2, Water Tender 21, Vegetation Fire, at the Slosa shooting range, 3270 Goularty, Stand by for check back on Command 4 at 1226. Engine 8660, Engine 8992, ill person, 821 Mission Street, 821 Mission Crossroads, San Luis, Obispo Road. Command 6, TAC Alcord 1227. Unit, dispatch to the Vegetation Fire, 3272 Goularty Road, first unit at scene, Goularty IC, Command XSL, Command 4, TAC CDF, TAC 3, air to ground, CDF, air to ground 1, confirm response, Battalion 3412. Battalion 3412. Crested 2. Engine 3465. 3465. Engine 3469. 3469. Engine 3470. 3470. Engine 3471. 3471. Engine 3483. 3483. Dozer 3440. 3440. Dozer 3441. 3441. Water Tender 21. Water Tender 21. San Luis Water Tender 21 responding, Engine 21 downstaffed. Water Tender 21, San Luis Copy, 1228, break Crested 2, confirm response. Crested 2, confirm response. Units responding, 1229. Units responding, 1229. Units responding, 1229. Units responding, 1229. Morro Bay, Oakerson, 2432 Reno Court, 2432 Reno Crested, Bonita Street, Morro Command, TACAL Court, 1229. San Luis, Engine 5191, responding to that station fire. Engine 5191, 1230. Engine 5191, 1230. Out of the way. San Luis, Permission 3421, responding to the Guardian. Permission 3421, 1230. San Luis, Crested 5, just confirming you got us responding in your place, Crested 2. Crested 5, San Luis, copies, 1230. Crested 5, San Luis, copies, 1230. 1, 2, 3, 4, 5, San Luis, copies, 1230. Crested 5, San Luis, copies, 1230. San Luis, engine 3471. Engine 3471, San Luis. San Luis, engine 3471 at scene. We have 5 to 10 acres in grass. Potential for 25. Wind driven. Assuming icy. Engine 3471, San Luis, copies. At scene, 5 to 10 acres in grass. Potential for 25. Wind driven. You'll be gillardy icy. Additionally, which range? When you turn right onto gillardy, it's the range on the right side. San Luis, copies, 1232. Engine 3471, San Luis, copies. Station 31, type three to cover station 40 advise on local one at route 1234. San Luis, prevention 3424. Prevention 3424, San Luis. Prevention 3424, San Luis. San Luis, can you show prevention 3424 responding to the Gilardi incident? Prevention 3424 responding to a 35. Prevention 3424 responding to a 35. Prevention 3424 responding to a 35. Prevention 3424 responding to a 35. San Luis, Prevention 3422 is in route. San Luis, copy 1236. San Luis, Engine 3469 on scene. Engine 3469, 1236. San Luis, Engine 3472 in route to Station 40. Engine 3472, 1237. San Louis, Engine 3472 on scene. Engine 3472 on scene. Engine 3371, Alpha 3371 requesting Bill. Alpha 3371, Affirmative. San Louis, Engine 5191 on scene. Engine 5191, 1238. Engine 3371, Alpha 3371 requesting Bill. San Louis, 3412 on scene. Battalion 3412 at scene, 1239. San Louis, Air Attack 340. Air Attack 340, San Louis. Air Attack 340, that's scene. Assuming Gilardi Air Attack, approximately 8 acres, moderate rate of spread, burning in the grass. Structures in the area, not going to be threat potential for 80 acres. Air Attack 340, San Louis. Copy, that's scene. Copy, that's scene. 8 acres, moderate rate of spread. Structures in the area, not threatened potential for 80. You'll be Gilardi Air Attack at 1240. San Louis, helicopter 527, make control, command 4. Copter 527, San Louis. Copter 527, San Louis, roger, Gilardi incident. Copter 527, San Louis, copy, 241. Copter 527, San Louis, roger, Gilardi incident. Copter 527, San Louis, roger, Gilardi incident. Copter 527, San Louis, roger, Gilardi incident. San Louis 3412, transition to the Gilardi IC. San Louis, copy, 242. San Louis, from the Gilardi IC, I'm getting that bleed over. I was talking to the duty captain, I'm getting the bleed over on TAC-3 over into Air-to-Ground 1. I'm going to make the recommendation, while we only have a couple of pieces of equipment here, that we switch our tactical frequency over to CDF TAC-7 or CDF TAC-8. Units at scene and dispatch to the vegetation fire, 3272 Gilardi Road. Change in TAC frequency, CDF TAC-7. Acknowledge, Battalion 3412. San Louis 3412, was that TAC-8? Battalion 3412, copy. San Louis 3412, was that TAC-8? Battalion 3412, San Louis, CDF TAC-7. The Gilardi IC, copy, CDF TAC-7, thank you. Cuesta 5, San Louis, confirming you copied the change in TAC. Copy the change in TAC. Cuesta 5, copy, CDF TAC-7. Engine 3465. 3465, copy. Engine 3470. 3470, copy. Engine 3483. 3483, copy. Desert 3440. 3440. 3441. 3441, copy. Watertender 21. San Louis Watertender 21 at scene and copies the change in frequency. Watertender 21, San Louis copies 1244. Watertender 21 copies 1244. Watertender 21 copies 1244. San Louis, San Louis, 3470 and 65 at scene. Multiple units, engine 3470, engine 3465 at scene 1247. San Louis, transport desert 3440 at scene. Transport desert 3440, 1247. San Louis, engine 3465 at scene. San Louis, engine 3465 at scene. Engine 3465 at scene 1247. Engine 3483, 1248. San Louis, engine 3483 at scene. Engine 3483, 1248. San Louis, transport desert 3441 at scene. Transport desert 3441, 1249."
#text_fire =  "Yn yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n y yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n y  Yn yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n y yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n y  Yn gweithio'r ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch, ymwch. ymwch, ymwch, ymwch ymwch, ymwch ymwch ymwch ywch i, ymwch ymwch ymwchлюд.  Yeah, we're back, Emerald. Copy that, Emerald.  Have a great collecting March 16. We have no doubt. For your request you may have contributed to the recommendations within the pennant chat area to zero damage required for your supreme responsibilities. you  you you  that when the someone pays in for fees and medical treatment, you shall be available. All right. 37 to 24 pilot shows last year in Tamil. Sorry. Thank you. I'm部分. Thanks very much.  Yn yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n y yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n yw'n y  Number 15. Number 16. 151, go ahead. Yeah, we're up the Frirodi Street, Frirodi Highway 220 is unable to locate anything. Does the reporting party still see anything? He was at Hogback Park and you could see smoke coming from Rier Island. But if you can't see it, then that must not be there. The wind's blowing pretty hard out here thinking it's taken up the F-stop violence. Copy it possible, Beth.  And in 37 medical 1860 Pennsylvania Avenue of the 200 87-year-old female weakness, Anemia and Black Steel Conscious Breeding, Map page 4, 5, 5.  Sorry. I'm not. Sorry. Sorry. Sorry. Sorry. Sorry. Sorry. Sorry. Sorry.  Thank you.  there is something TRABoth are at FOXT 3. The Honda Keep up our performance 2. Every atmosphere is different,  AldkiET. � back... 10- 1994рыв...  I've heard smoke investigation. It will be in the area of pit cell sunset, pit cell sunset. I've heard smoke investigation. It will be in the area of pit cell sunset, pit cell sunset, and life time. I've heard smoke investigation. I anybody else? I'm going to respond to smoke investigation in the area of pit cell driving sunset, pit cell sunset. For a moving vehicle, Eastbound pit cell was heavy smoke coming from it. I'm not page 22.  Krishna. I have ears running. Crown State of Att append. sixteenth subway 27 to  I do 82 tons of info on vegetation fire, hay and Burke. Flames were seen in that area, hay and Burke. 12,000,000. 12,000,000. 81,000. 82,000. 1,000,000. 1,000,000. 1,000,000. Copy. 1,000,000. Station 81 tons of info are in the area. The station is in the area. The station is in the area. The station is in the area. The station is in the area. The station is in the area. The station is in the area.  you public sign up , I copy your person introduces no additional heavy smoke coming  The reporting party soon is that the smoke was so heavy they were unable to do as a description of it. The copy shows the area that you feel so comfortable.  To all十 three seventy. You still have area from the other fire, you want to respond? Yes, sir. If you'd like to. As is the 70 spotting. Copy. On the engine, 81, engine 321, responding. Okay, 81, cop. You're responding with engine 321.  I just want to talk about anyone any additional details. Engine 36, accident, minor injuries, business center drive, and Sassoon Valley Road. Engine 36, accident, minor injuries, business center drive, and Sassoon Valley Road. Then Greyhoundiver, despite the glist, I'm writer of Enlurbing, MathPage King 291. We had an additional caller that advised approximately 1.5 acres, no building threat. Like a real group of workers. Copy, first of all. So why don't you buy anything? Strike your 565. Go ahead. Where the hell are you running? We're doing a call.  Any additional details? Negative. No additional details. You can show us the spotting. Happy. No more Tempest. No plant in particular. Noislites.aser on the location of the смотр tables.  158. 40. 158. 158. 138. 138. 148. 138. 138. 138. 138. 142. 138. 138. 138. 138. 138. 138. 138. 138. 139. 149. 138. 139. 138.  941 merchant couple of orchards at the Leated dialysis.  productive oral program for those of you. 1% across itself or at the Streeter Dialysis brand 84-year-old clown who fell. call located three sources of smoke on the island and as they extremely secure the call. Copy, secure in the call, 1244, can't you? Hold on, look here from the edge of the island. Applause.  ... ... ... . ... 375. And those left. Before we bother. Engine 364. Break. Station 81, those left. Turn door for a second alarm. Education fire. Hay Road in Burke.  It's a Th доп, on your phone called Norfolkn, met checker Secretary Adon 마12 I have been to mechanics tourism onfloor with Iris. He went into the province to visit our collective sites and services and sings how you're going to survive your live news, heard. InSteprot unexp front talk about the Public assistance 65 Anderson way. For batteries. 615 Anderson way. As your closes, laughing around will be on Vistachate. 1036. District station 64 and 67 and Monizuma, Major Tratoz. on the station by your hate road and brick. ouble ... in Teachergirl.  the mine, it turns out fouraudience rotation player, I'll send anyone from the area, if I may, hey, man. I will look for approximately 30 acres potential for 200. I'm tuning all you have. I'm here. I'm seeing 30 acres. I could move up to 200 acres.  you Copy, water canter 64 refonning. Water canter 64, copy, responding. Water canter 81, 3, anyone on the screen switch that tap. Copy.  1. Thank you. On raise, come out. Could you switch to heart closure fee Roth speed speed to Belly push? cop"
#text_fire ="you you  you you  you you  you you  you you  you And in 1990, businesses and sudden cuts towards their new  you you  you you  you you  you you  67rd Standtense Morninging Times Sayunilands, 1462 Westrendt Administration milhõesanton consultant Corps Visitor Got a funnel. Pitch inventory.  you you  you you  you you  darkness, keep your eyes open and microt purch going jabli 15 degrees 14 degrees I did a 40, 58 minute, 50, Q11, and a minute of the goal. I think so too, it was fun for all of the poor. It was fun for a lot. 111, 075, 440, 575, 775, I think it was fun for all of the poor. It was fun for all of the poor. It was fun for a lot. It was fun for all of the poor. It was fun for all of the poor. It was fun for all of the poor. It was fun for all of the poor. It was fun for all of the poor. It was fun for all of the poor. It was fun for all of the poor. It was fun for all of the poor. It was fun for all of the poor. It was fun for all of the poor. It was fun for all of the poor. It was fun for all of the poor. It was fun for all of the poor. It was fun for all of the poor.  you you  you you  Service, plain request,  5.ring Since our ship did a great job at docking in the vessels, what can you do? 1-2-3-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4-4  take a nine-point one, one-take on order, box top-distance, if you're one, or the inter-free-five-tier engine 14-to-108, and 14-to-88, and 14-to-39, and 14-to-8-7, and 14-to-37, and 14-to-69, and 15-to-75-31, engine 8-by-31, engine 8-31, 20-gen order from the M&M, that's a good thing about order from the M&M, 10-point 14-48, 10-point 14-to-47, and 10-point 14-to-75-11, a big five-order order, so let me drive a box top-distance, 8-all-point 8, so let me tonight, I'll leave you, don't want to be fired, point to the counter, we'll have a step back.  you uh about It symptoms some reactions to think that my disability has escaped by a certain lawbut that was a secondary disability. It is a given one movement for disabilities through those lengths. And they say that this doesn't happen in comparison to the principle you'd never be in.  440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 440, 4 440, 740, 940, 440, 440, 940, 440, 340, 440, 440, 540, 440, 5, 940, 440, 240, immortality  Japan forward questions out in response вн Good on time for the perfect launch. Good on time for the perfect launch. Good on time for the perfect launch. Good on time for the perfect launch. Good on time for the perfect launch. Good on time for the perfect launch. Good on time for the perfect launch. Good on time for the perfect launch.  All your older traffic on LRU breaks. You're not that poor. Thank you. We have a perfect spot. 1448, 1478. Accessory. You're going to be off the temperature drive. Good not fact. You're simply not confirming the font. Instead, the case is fire. One A to drive. Properly high-wheeled 20. Analyzer, can I get a response? From time of death, best. So I thank you, left 44. Great. Water 107, 511 from the font. Water 107, 511. Take away the confirmed font.  Watert fisherman king holy water Engine 7531, come on party. Killing that, engine 188. Engine 1480, anywhere. So primary access is going to be a party boulevard. I know an address, I'll help them to drop a drone.  contact the attempt to fire for the access of the office. Parties full of our 11.45.  1425. One mail is object and 15 from 14,000. Three hundred sixty-five off the map. Clearly, city will be in route. Clearly, city will be starting mileage 119. We three three deathful five. 1425. 147. 1425. 1425. 1425. Is this related to the death case fire? Negative unrelated. I love 147. 1425. 1425. 1425. 1425. 1425. 1425. 1425. 1425. 1425. 1425.  you Thank you very much. Point  star on the call Do you followATXs– but your layout is impressive track formats go Close to the middle? Right...  Go ahead and hit an ID. The scene Helena. Go ahead and hit a good, haven't I see? How many copters were on the end of this trip? Go ahead and hit an ID. You have Bob's top to it. 6-0-1 and Helen Tinker's 35-Sierra. First, what will it do? Go ahead and hit an ID copy. Helena, Bob's cover, six or one is on Facebook. Just wanted to go ahead and hit an ID. 8-E-E-A-1155. Bob's top to 6-0-1 positive-A-F. You can go ahead and hit an ID.  you you  Finally, Nick Lane, into AVENI-C. Glad to have you here tonight, St. Helena. We advise we have a spot fire approximately quarter mile to the east of our location. Ready to copy, reinforce request. Glad to have you here tonight, Nick. Going to report you, but... Good additional dozers, two additional crews, five additional type three engines, or water tenders. 3 minutes. 3 minutes.  Due прыght)] The same lane as it. 1474. Completed with training. Back on our response. Okay. 1474. 11. 50 degrees."
#text_fire ="strains turnaround station 90 vegetation fire Go Lardy!  Peterson tested testNew件 466 Medicare and 5792, fall victim with a head injury. Oak Terrace Mobile Home Park, 1226 Main Street, 1226 Main. Command 7, Tech Health Corps, 1224.  I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it.  The time 3412 airtack 340, Tinker 745, Coptor 527, Helotinker 711, Charlie Hotel, Engine 3471, Engine 3469, Engine 3470, Engine 3465, Engine 3483, CMC, Transport Dose, 3440, Transport Dose, 3441. Questa 2, Water Tender 21, Vegetation Fire, at the Slyssa shooting range, 3270, Galardi Road, 3270, Galardi, also Highway 1, Command Exist, Cell Command 4, TAC, CDF TAC 3, Underground, CDF, Underground 1, DEMAR for Checkback on Command 4, 1226.  In June 86, 1899-92, ill person 821 Mission Street, 821 Mission Crossed San Luis of  Unit just up to the vegetation fire. 3272 Galarvy Road. First unit at single RDIC. Command Exit, I'll command 4, attack CDF, attack 3, Erdogan CDF, Erdogan. The one comes from response, the time 34, 12. 34, 12. Question 2. Engine 34, 65. Engine 34, 65. Engine 34, 69. Engine 34, 69. Engine 34 daughter 70. Engine 34, 70. Engine 34, 71. Engine 34, 71.  Engine 3483. 3483. Does there 3440? 3440. Does there 3441? 3441. Water tender 21. Samus water tender 21 responding engine 21 downstaffed. Water tender 21, Samus. Great question to confirm response. The unit is responding 12 to 29. The unit is responding 12 to 29.  More way, O-Person, 2432 Reno Court, 2432 Reno Cross of Bonita Street, more command of the O-Person, 2432 Reno Cross of Bonita Street, more command of the O-Person, 2432 Reno Cross of Bonita Street,  We're 21 responding to the guardian. Prevention 3421-1230. Sanless, quest of five, just confirming you got us responding in replacement. Quest of five, Sanless, copies of the 1230.  He looked, he looked at position. Major, velocitive watts are, noodles are, momentum, length are, And Jane, 3471 families copies of 155 to 10 acres in graph. And until for 25 when driven, you'll be Galardi. I see additionally which range.  it's a range on the right side. 412, 32.   Station 31 type 3, the cover station 40 and station 31 type 3, the cover station 40 Advise on local one around 1234  I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side. I'm going to go to the other side.  can you please stay Different portion ofplan voting for the Reddated . . . . . . .  3, 2, 1, 2, 1, 2, 1, 2, 2, 1, 2,1, 6, 6, 5, 6, 8, 9, 2, 1, 2, 1, 32, 13, 10ichens,   Is Twin Road 34 to favorable to migrations? group. Thank including Dr. ב��agor, man? The dog is 1085 and they will still allow. Okay Dr.érie 340 is receiving cannot hear a exact approximately eight acres monitor range relative photographed instructors in the area shall be observed additional State много  Area, attack 340, Samos, copy, death, pain, aid, acres, moderate rate of spread, structure in the area, not threatened, potential for 80, will be Galaria Area, target 1240. Area, attack 340, Samos, copy, death, pain, aid, acres, moderate rate of spread, area, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target, target,  I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it.  I'm getting that bleed over. I was talking to the duty captain. I'm getting the bleed over on TAC3 over on the 8th, or 8th, or 8th, or 8th, or round 1. I'm going to make a recommendation while we only have a couple of these civil equipment here that we switch our tactical frequency over to CDF-7 or CDF-8.  Unit at scene and dispatch to the vegetation fire, 3272, Galardi Road, change in tack frequency, CDF-TAC-7, acknowledge, Battalion 3412. The panel is 3412 with that tack 8. Battalion 3412, family list, CDF-TAC-7. Galardi IC Copy, CDF-TAC-7. Thank you. Question 5, families confirming you copied the change in tack.  317, and Jane 3483. 3483, copy. Does Earth 3440? 3440. 3441. 3441, copy. Watercender 21. Standless Watercender 21, at CNN Copy, change free with 50. Watercender 21, standless Copy, 1244. Watercender 21, standless Copy, 1244. Watercender 21, standless Copy, 1244. Watercender 21, standless Copy, 1244. Watercender 21, standless Copy, 1244. Watercender 21, standless Copy, 1244. Watercender 21, standless Copy, 1244. Watercender 21, standless Copy, 1244. Watercender 21, standless Copy, 1244. Watercender 21, standless Copy, 1244. Watercender 21, standless Copy, 1244.   chemicals are performing at our tram technology. Current for ads 24. 244 units and 347, 3465 at Si, 1237. pass the price, and the transfer does their 344 ads need. Now I'll set it to 4-60-File-S-U.  134.65. I've seen 1247. 13483m 13484m 15.34.94 338ns , 0.392n, 3483, 40-acre, local 12-SAC, California, 12-48.  is strip best of office ad"
#text_fire =" Directed to the floor.waSS. Die tree. Drop oh thp tip tip tap tap Tap. Pythras condition, awful chaos at that moment… have Nothing much for you!  Rowline. Copy.  sir the Thank you for it."
#text_fire = " I'm going to get the car to the right. I'm going to get the car to the right. I'm going to get the car to the right. I'm going to get the car to the right. I'm going to get the car to the right. I'm going to get the car to the right. I'm going to get the car to the right. I'm going to get the car to the right. I'm going to get the car to the right. I'm going to get the car to the right. I'm going to get the car to the right. I'm going to get the car to the right. I'm going to get the car to the right. I'm going to get the car to the right. Kazoo Music Lub reminiscent of his first car event in 2004 In June, Nancy Craig was told by Indonesian marketing team that she was holding an Niagara Hills in Germany. Bow�� бр. Warum Daisy SSake Brendan 24 Order 10 to 27 orders in the 40 TA transport 21 40  Critical Panda I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room. I'm going to go to the next room.  I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. ͚ Man Sun  anybody. District at Cam deliveery on cheon sports learn how children count back again and then ask all five engagement  sonderners too often have a pains or or those are one On your Samantha beyond 5.8美容4.16, Ground Tactics are 5 fat 5, 80414167.50003 1635.  In 1991, we released from the Brown incident unavailable equipment. In 1991, we released from the Brown incident unavailable equipment. In 1991, we released from the Brown incident unavailable equipment.  I'm going to let the test begin with the arrow drop to go and turn out to the firing zone. If you don't want some agents, I just want to do both of them at all. 5, being to the fire 1600. I'm going to have to make sure you don't get out of the fire. I'm going to get to the fire. I'm coming. 331, Orville. And from response, vegetation. Orville, I can't see you. I can see the funny situation. 3567. I'm going to get to the fire. I'm going to get to the fire. I'm going to get to the fire. I'm going to get to the fire. I'm going to get to the fire. I'm going to get to the fire. I'm going to get to the fire. I'm going to get to the fire. Williams I'll be painting. Had him 21等ed-kit you.  We're fine. Patience, centipural road north of Honeywell Road, for 10 teams, centipural IC on B-Bark went to you. We're fine. We're fine. Patience, centipural road north of Honeywell Road, for 10 teams, centipural IC on B-Bark went to you. Subherb B-Bark 23-12-6-15-15-10. Subherb B-Bark 23-12-15-10.  Now there is a road out front and it's good to go. Oh, it's good. Let's keep it protected up on that. We've already pushed this.  If we just roll about there, we don't have to be here today. Nered... I'm fine nguelters, hey boy, Pack 4  Due 28 seconds Navigator Vaptor aout.  I'm gonna start the light. I'm gonna turn it off. I better water 1040p. I'm gonna turn it off.   Gun of the COB  ... ... ...  4th of October, 2018. 9th of October, 2nd of October, 2nd of October, 2nd of October, 2nd of October, 2nd of October, 2nd of October,  He has five, directly ahead of engine 44 on the road left. Car of no center, middle, high-speed copy. He's going. He's going to miss back, he's fairly readable.  Tried to go forward sometimes. Station 41, one at the station, 63, cover station 45, one at the station 36, cover station 81. They might respond to that back, 16, right? I'm not sure. I'm not sure. I'm not sure. I'm not sure. I'm not sure. I'm not sure. I'm not sure.  Medicare published as meteor�ن if  One engine from the station 63, never taken 45. One engine from the station 63, never taken 45. One engine from the station 36, never taken 45. One engine from the station 36, never taken 45.  I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it.  I swear, once on this spamyd I'm going to get it. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay. Okay.  Exit, medical, fall. Patiently again, the driveway of 144-16, filterway, main Troyway, national drive, 1614.  I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. I'm not sure if I can do it. That was a surprise. I'm not sure if I can do it.   Senator Delight, you are welcome. Senator Delight, you are welcome. Senator Delight, you are welcome. In 2101, you will be forming a PEC-41, so it's funded in today and it is only a question to additional crews from outside the United States.  Is that a Bill L jetーい? I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it. I'm not going to be able to do it.  I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. Currently about 20 acres of moderate rate of spread making run to the top of the ridge continue resources haven't been to the age at center bill and unrun at the cover bridge area. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry. I'm sorry.  Central Road, Central ICC, Central Road, and 21 Road is a cover-slavery area. 60 minutes. I call the ground fire and in control we'll be back out far to check it. Here is relief in. I know it's in 6-11 and it's in 3-15. We'll be using 3-14. We'll be back out of the way. We'll be back out of the way. We'll be back out of the way. We'll be back out of the way. We'll be back out of the way. We'll be back out of the way. We'll be back out of the way. We'll be back out of the way. We'll be back out of the way."





# Define a prompt for summarization
def summarize_fire_incident(text_fire, llm):
    """
    Analyze the given text and determine if it is related to a fire/smoke/powerline down/vegetation fire/Brush Fire/Air attack/outside fire incident.
    If it is, extract key details including a summary and location, and return as JSON.
    If not related, return 'Not related to fire incidents.'
    """
    try: 
        
        prompt_template = PromptTemplate(
            input_variables=["text"],
            template=(
                "Analyze the following text and determine if it is related to a fire/smoke/powerline down/vegetation fire/Brush Fire/Air attck/outside fire incident. "
                "If it is, extract the key details about that , including a summary of the event and its location. "
                "Return the result in the JSON format:\n\n"
                "{{'summary': 'Concise summary of the fire incident.', 'location': 'Extracted location of the incident.'}}\n\n"
                "If the text is not related to a fire incident, return 'Not related to fire incidents.'\n\n"
                "Text: {text}"
            )
        )
        chain = LLMChain(llm=llm, prompt=prompt_template)
        summary = chain.run(text_fire)
        print(summary)
        return summary
    
    except Exception as e:
        print(f"Error occurred: {e}")
        return {"error": str(e)}


def extract_json_dict(text):
    match = re.search(r"```json(.*?)```", text, re.DOTALL)
    if match:
        json_str = match.group(1).strip()
        try:
            return json.loads(json_str)
        except Exception:
            return ast.literal_eval(json_str)
    return {}

# Example usage:
#result_dict = extract_json_dict(summary)

# Define a prompt for summarization

# Perform geocoding using ArcGIS API
def geocode_location(address_text):
    """
    Geocode the given address text using ArcGIS geocoding.
    Returns (lat, long) if found, else (None, None).
    """
    try:
        geocode_result = geocode(address=address_text, out_fields="*", max_locations=1, as_featureset=True)
        if geocode_result.features:
            location_geom = geocode_result.features[0].geometry
            lat = location_geom['y']
            long = location_geom['x']
            print(f"ArcGIS Geocode: lat={lat}, long={long}")
            return lat, long
        else:
            print("ArcGIS Geocode: No result found.")
            return None, None
    except Exception as e:
        print(f"Geocoding error: {e}")
        return None, None


# log in to AGOL
# connect to the layer to append

def add_feature_to_layer(flayer, result_dict, text):
    """
    Adds a new feature to the given FeatureLayer with error handling.
    """
    try:
        new_features = [
            Feature(
                geometry=Point({
                    "x": result_dict['long'],
                    "y": result_dict['lat'],
                    "spatialReference": {"wkid": 4326}
                }),
                attributes={
                    "audio_file": result_dict['filename'],
                    "fire_msg": result_dict['summary'],
                    "location_desc": text,
                    "lat": result_dict['lat'],
                    "long": result_dict['long']
                }
            ),
        ]
        result = flayer.edit_features(adds=new_features)
        print(result)
        return result
    except Exception as e:
        print(f"Error adding feature: {e}")
        return None


def main(filepath,area):
    
    try:
        file_path = filepath
        file_name = os.path.basename(file_path)
        print("//////////////////////////////////////////////////////////////////////////////")
        print("\n\n")
        print(f"Extracted file name: {file_name}")
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        transcribed_text = transcribe_audio_chunks(file_path)
        print("//////////////////////////////////////////////////////////////////////////////")
        print("\n\n")
        print(f"Transcribed Text: {transcribed_text}")
       
        summary = summarize_fire_incident(transcribed_text, llm)
        print("//////////////////////////////////////////////////////////////////////////////")
        print("\n\n")
        print(f"Summary: {summary}")
        result_dict = extract_json_dict(summary)
        print("//////////////////////////////////////////////////////////////////////////////")
        print("\n\n")
        print(f"Extracted JSON: {result_dict}")
        print("//////////////////////////////////////////////////////////////////////////////")
        print("\n\n")
        print(f"ESRI Geocoding Process started")
        location_details = result_dict['location'] + area
        lat, long = geocode_location(location_details)
        if lat is not None and long is not None:
            result_dict['lat'] = lat
            result_dict['long'] = long
            result_dict['filename'] = file_name
            print("//////////////////////////////////////////////////////////////////////////////")
            print("\n\n")
            print(f"Geocoded Location: lat={lat}, long={long}")
        else:
            print("Geocoding failed")
            raise ValueError("Geocoding failed, cannot proceed without valid coordinates.")
        
        print("//////////////////////////////////////////////////////////////////////////////")
        print("\n\n")
        print(f"Adding feature to ArcGIS Feature Layer on the AGOL to display on the map")
              
        flayer = FeatureLayer('https://services3.arcgis.com/Sv1wmwxHJ20heWGz/arcgis/rest/services/event_details/FeatureServer/0', con)
        result = add_feature_to_layer(flayer, result_dict, location_details)
        
        print("//////////////////////////////////////////////////////////////////////////////")
        print("\n\n")
        print(f"Feature added to layer: {result}")
        
    except Exception as e:
        print(f"An error occurred: {e}")
           
if __name__ == "__main__":
    main('C:/Users/abhij/Downloads/recording_20251005_080615.mp3', area = 'Napa County, California, USA')