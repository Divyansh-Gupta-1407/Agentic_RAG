import os
import chromadb
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv

load_dotenv()

def init_vectorstore():
    print("Initializing Chroma VectorStore...")
    
    # Initialize Google Embeddings
    # Using text-embedding-004 which is the recommended Gemini embedding model
    embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
    
    # Connect to local ChromaDB
    chroma_client = chromadb.PersistentClient(path="./chroma_db")
    
    # Create or get collection
    collection = chroma_client.get_or_create_collection(name="financial_reports")
    
    # Check if already populated
    if collection.count() > 0:
        print(f"VectorStore already populated with {collection.count()} documents.")
        return

    print("Inserting mock financial report documents...")
    
    documents = [
        "The Q3 Financial Report indicates a strong quarter for the company, with total revenue reaching $2.1 million, driven primarily by enterprise software sales.",
        "Operating expenses for Q3 increased by 15% compared to Q2, largely due to a $600,000 investment in R&D and a $450,000 marketing campaign.",
        "Net profit margin for Q3 stood at 18%, a slight decrease from Q2's 20% due to the increased R&D spending, but expected to yield long-term benefits.",
        "The CEO highlighted in the Q3 summary that the new AI product launch contributed to 30% of the quarter's net new revenue.",
        "Looking ahead to Q4, the company projects revenue to hit $2.5 million, assuming current market trends hold."
    ]
    
    # Generate embeddings and add to Chroma
    # We add IDs and metadatas
    ids = [f"doc_{i}" for i in range(len(documents))]
    metadatas = [{"source": "Q3 Report", "page": 1}] * len(documents)
    
    # Langchain's embedding model has `embed_documents`
    embedded_docs = embeddings.embed_documents(documents)
    
    collection.add(
        embeddings=embedded_docs,
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )
    
    print("VectorStore initialization complete.")

if __name__ == "__main__":
    init_vectorstore()
