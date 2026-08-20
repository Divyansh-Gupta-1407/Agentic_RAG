from typing import TypedDict, Optional, List
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from app.agents.rag_agent import get_rag_chain
from app.agents.sql_agent import get_sql_agent
from pydantic import BaseModel, Field

# Define State
class AgentState(TypedDict):
    question: str
    needs_rag: bool
    needs_sql: bool
    rag_result: Optional[str]
    sql_result: Optional[str]
    final_answer: str

# Define Router output schema
class RouteDecision(BaseModel):
    needs_rag: bool = Field(description="True if the question asks about documents, financial reports, summaries, or non-metric text.")
    needs_sql: bool = Field(description="True if the question asks about database metrics, specific revenue numbers, departments, or internal data.")

# Setup Graph Nodes
def router_node(state: AgentState):
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash")
    prompt = f"""
    Analyze the following user question and decide if it needs to query a vector database (for document summaries/reports) and/or a SQL database (for structured internal metrics).
    
    Question: {state['question']}
    """
    
    structured_llm = llm.with_structured_output(RouteDecision)
    decision = structured_llm.invoke(prompt)
    
    return {"needs_rag": decision.needs_rag, "needs_sql": decision.needs_sql}

def rag_node(state: AgentState):
    rag_chain = get_rag_chain()
    result = rag_chain(state["question"])
    return {"rag_result": result}

def sql_node(state: AgentState):
    sql_agent = get_sql_agent()
    result = sql_agent(state["question"])
    return {"sql_result": result}

def synthesizer_node(state: AgentState):
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash")
    
    context = []
    if state.get("rag_result"):
        context.append(f"Document Summary:\n{state['rag_result']}")
    if state.get("sql_result"):
        context.append(f"Database Metrics:\n{state['sql_result']}")
        
    combined_context = "\n\n".join(context)
    
    prompt = [
        SystemMessage(content="You are a helpful assistant that synthesizes information from multiple sources to answer the user's question clearly. If both sources are provided, compare them if asked."),
        HumanMessage(content=f"Context from sources:\n{combined_context}\n\nUser Question: {state['question']}")
    ]
    
    response = llm.invoke(prompt)
    return {"final_answer": response.content}

def should_route_rag(state: AgentState):
    if state.get("needs_rag"):
        return "rag_node"
    return "synthesizer_node"

def should_route_sql(state: AgentState):
    if state.get("needs_sql"):
        return "sql_node"
    return "synthesizer_node"

# Compile Graph
workflow = StateGraph(AgentState)

workflow.add_node("router", router_node)
workflow.add_node("rag_node", rag_node)
workflow.add_node("sql_node", sql_node)
workflow.add_node("synthesizer_node", synthesizer_node)

# Set entry point
workflow.set_entry_point("router")

# Add conditional edges from router
workflow.add_conditional_edges("router", should_route_rag, ["rag_node", "synthesizer_node"])
workflow.add_conditional_edges("router", should_route_sql, ["sql_node", "synthesizer_node"])

# Edges from agents to synthesizer
workflow.add_edge("rag_node", "synthesizer_node")
workflow.add_edge("sql_node", "synthesizer_node")

# End edge
workflow.add_edge("synthesizer_node", END)

# Compile
app = workflow.compile()
