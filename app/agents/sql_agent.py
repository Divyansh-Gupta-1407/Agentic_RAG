import os
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

def get_sql_agent():
    # Setup Database Connection
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5433/enterprise_db")
    db = SQLDatabase.from_uri(DATABASE_URL)
    
    # Setup LLM
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash")
    
    # Create SQL Agent
    agent_executor = create_sql_agent(
        llm=llm,
        db=db,
        agent_type="openai-tools", # gemini supports openai-tools format in langchain
        verbose=True
    )
    
    def sql_function(question: str):
        try:
            response = agent_executor.invoke({"input": question})
            return response["output"]
        except Exception as e:
            return f"Error querying database: {str(e)}"
            
    return sql_function
