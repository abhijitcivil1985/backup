

import os


repo_path = r"C:\Personal\Study\Courseera\Deep learning\Code\code_checker"


python_files = []
for root, _, files in os.walk(repo_path):
    for file in files:
        if file.endswith(".py"):
            with open(os.path.join(root, file), "r", encoding="utf-8") as f:
                python_files.append((file, f.read()))



from langchain.chat_models import ChatOpenAI
from langchain.agents import initialize_agent, Tool
from langchain.agents.agent_types import AgentType

x = "xxx"
llm = ChatOpenAI(model="gpt-4",api_key=x, temperature=0)

def check_code_with_gpt(code: str):
    prompt = f"""You're a code reviewer. Find performance or code quality issues in the following code and explain why they're problematic:\n\n{code}"""
    return llm.predict(prompt)

tools = [
    Tool(
        name="Code Quality Analyzer",
        func=lambda code: check_code_with_gpt(code),
        description="Analyzes Python code for performance and style issues"
    )
]

agent = initialize_agent(tools, llm, agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION, verbose=True)

# Ask a natural question
agent.run("Analyze all files and tell me which parts are inefficient or badly written.")

report = ""
for filename, code in python_files:
    analysis = check_code_with_gpt(code[:4000])  # Truncate if too long
    report += f"### File: {filename}\n{analysis}\n\n"

with open("code_review_report.md", "w") as f:
    f.write(report)

