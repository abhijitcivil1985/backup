# fire_county_agent.py

import pandas as pd
from shapely.geometry import Point, box
from langchain_openai import ChatOpenAI
from langchain.agents.agent_types import AgentType
from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent

# 1. Load CSVs
fire_df = pd.read_csv('https://firms.modaps.eosdis.nasa.gov/content/notebooks/sample_viirs_snpp_071223.csv')

county_df = pd.read_csv("county.csv")  # Must have columns: County, min_lat, max_lat, min_lon, max_lon
county_df.rename(columns={
    'Min Lat': 'min_lat',
    'Max Lat': 'max_lat',
    'Min Lon': 'min_lon',
    'Max Lon': 'max_lon',
    'County': 'County'
}, inplace=True)



# 3. Create LangChain agent with both DataFrames
api_key = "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"  # Replace with your OpenAI API key

agent = create_pandas_dataframe_agent(
    ChatOpenAI(model="gpt-4o", api_key=api_key),
    [fire_df, county_df],
    verbose=True,
    agent_type=AgentType.OPENAI_FUNCTIONS,
    allow_dangerous_code=True,
    max_rows_to_sample=None
)

# 4. Run query
def main():
    while True:
        query = input("\nAsk a question about fires or counties:\n> ")
        if query.lower() in {"exit", "quit"}:
            break
        try:
            response = agent.invoke(query)
            print("\n GPT-4 Agent Response:\n")
            print(response['output'])
        except Exception as e:
            print(f"\n Error: {e}")

if __name__ == "__main__":
    main()
