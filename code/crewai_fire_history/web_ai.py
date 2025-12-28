import os
import yaml
from crewai import Agent, Task, Crew

from pydantic import BaseModel, Field
from typing import List

class SocialMediaPost(BaseModel):
    platform: str = Field(..., description="The social media platform where the post will be published (e.g., Twitter, LinkedIn).")
    content: str = Field(..., description="The content of the social media post, including any hashtags or mentions.")

class ContentOutput(BaseModel):
    article: str = Field(..., description="The article, formatted in markdown.")
    social_media_posts: List[SocialMediaPost] = Field(..., description="A list of social media posts related to the article.")

# Define file paths for YAML configurations
files = {
    'agents': 'code/crewai_fire_history/config/agents.yaml',
    'tasks': 'code/crewai_fire_history/config/tasks.yaml'
}


# Load configurations from YAML files
configs = {}
for config_type, file_path in files.items():
    with open(file_path, 'r') as file:
        configs[config_type] = yaml.safe_load(file)

# Assign loaded configurations to specific variables
agents_config = configs['agents']
tasks_config = configs['tasks']

from crewai_tools import SerperDevTool, ScrapeWebsiteTool, WebsiteSearchTool

os.environ['OPENAI_MODEL_NAME'] = 'gpt-4o-mini'
os.environ['OPENAI_API_KEY'] = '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'
groq_llm = "groq/llama-3.1-70b-versatile"
os.environ['LLMA_API_KEY'] = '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'
os.environ['SERPER_API_KEY'] = '0ab0f85f7b6da984125dc5045cc98ac3937ceedf'

llama_API_KEY= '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'


from crewai import Agent, LLM

my_llma = LLM(
    api_key=os.getenv("LLMA_API_KEY"),
    model="groq/llama-3.1-70b-versatile",
    max_tokens=100
)


# Creating Agents
market_news_monitor_agent = Agent(
    config=agents_config['market_news_monitor_agent'],
    tools=[SerperDevTool(), ScrapeWebsiteTool()],
)

data_analyst_agent = Agent(
    config=agents_config['data_analyst_agent'],
    tools=[SerperDevTool(), WebsiteSearchTool()]
    
)

content_creator_agent = Agent(
    config=agents_config['content_creator_agent'],
    tools=[SerperDevTool(), WebsiteSearchTool()])
    

quality_assurance_agent = Agent(
    config=agents_config['quality_assurance_agent']
)

# Creating Tasks
monitor_financial_news_task = Task(
    config=tasks_config['monitor_financial_news'],
    agent=market_news_monitor_agent
)

analyze_market_data_task = Task(
    config=tasks_config['analyze_market_data'],
    agent=data_analyst_agent
)

create_content_task = Task(
    config=tasks_config['create_content'],
    agent=content_creator_agent,
    context=[monitor_financial_news_task, analyze_market_data_task]
)

quality_assurance_task = Task(
    config=tasks_config['quality_assurance'],
    agent=quality_assurance_agent,
    output_pydantic=ContentOutput
)

# Creating Crew
content_creation_crew = Crew(
    agents=[
        market_news_monitor_agent,
        data_analyst_agent,
        content_creator_agent,
        quality_assurance_agent
    ],
    tasks=[
        monitor_financial_news_task,
        analyze_market_data_task,
        create_content_task,
        quality_assurance_task
    ],
    verbose=True
)
result = content_creation_crew.kickoff(inputs={
  'subject': 'Summarize the current (03/31/2025) wildfire news in california'
})

print(result.pydantic.dict())
import textwrap

posts = result.pydantic.dict()['social_media_posts']
for post in posts:
    platform = post['platform']
    content = post['content']
    print(platform)
    wrapped_content = textwrap.fill(content, width=50)
    print(wrapped_content)
    print('-' * 50)
