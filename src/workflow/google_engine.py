"""
Google Gemini based workflow engine.
"""
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from src.workflow.instructions import AGENT_DIRECTIVES

def build_google_engine(access_key, operations):
    os.environ["GOOGLE_API_KEY"] = access_key
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
    
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", AGENT_DIRECTIVES),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ])
        
    agent = create_tool_calling_agent(llm, operations, prompt_template)
    return AgentExecutor(agent=agent, tools=operations, verbose=True)
