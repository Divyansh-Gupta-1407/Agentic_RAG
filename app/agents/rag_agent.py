import os
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv

load_dotenv()

def get_rag_chain():
    # Setup LLM
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash")
    
    # Setup Vectorstore
    embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
    vectorstore = Chroma(
        collection_name="financial_reports",
        persist_directory="./chroma_db",
        embedding_function=embeddings
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    
    # Create Prompt
    prompt = ChatPromptTemplate.from_template(
        """You are an assistant for question-answering tasks. 
        Use the following pieces of retrieved context to answer the question. 
        If you don't know the answer, just say that you don't know. 
        
        Context: {context}
        
        Question: {question}
        
        Answer:"""
    )
    
    def rag_function(question: str):
        # Retrieve context
        docs = retriever.invoke(question)
        context = "\n\n".join([doc.page_content for doc in docs])
        
        # Invoke LLM
        messages = prompt.format_messages(context=context, question=question)
        response = llm.invoke(messages)
        return response.content
        
    return rag_function
