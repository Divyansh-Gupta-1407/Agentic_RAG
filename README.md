# Multi-Agent Enterprise Knowledge & Analytics Engine

A stateful, multi-agent AI system built to intelligently route and answer complex user queries. Instead of a standard chatbot, this engine uses specialized agents to fetch and synthesize data from multiple sources.

## Features

- **Agentic Routing**: Powered by [LangGraph](https://python.langchain.com/docs/langgraph), a Router Agent determines if a query needs document retrieval, database querying, or both.
- **RAG Agent (Vector Store)**: Uses `ChromaDB` and Gemini embeddings to retrieve and summarize text from unstructured documents (e.g., financial reports).
- **Text-to-SQL Agent (Database)**: Uses Langchain's SQL toolkit to securely translate natural language into SQL queries against an internal `PostgreSQL` database.
- **Synthesizer Agent**: Merges the context from both RAG and SQL agents into a clear, cohesive final answer.
- **Streaming UI**: A modern, Tailwind CSS-based frontend built with FastAPI that uses Server-Sent Events (SSE) to stream the routing decisions, agent activities, and final response in real-time.

## Project Structure

```text
multi_agent/
├── app/
│   ├── main.py                 # FastAPI application & SSE streaming endpoint
│   ├── static/
│   │   └── index.html          # Modern Chat UI
│   └── agents/
│       ├── graph.py            # LangGraph workflow (Router + Synthesizer)
│       ├── rag_agent.py        # RAG agent implementation
│       └── sql_agent.py        # SQL agent implementation
├── scripts/
│   ├── init_db.py              # Script to populate mock metrics in Postgres
│   └── init_vectorstore.py     # Script to populate ChromaDB with mock reports
├── docker-compose.yml          # PostgreSQL database configuration
├── requirements.txt            # Python dependencies
├── start_server.py             # Script to start the Uvicorn server reliably
└── .env                        # API keys and Database URLs (not tracked in git)
```

## Prerequisites

- **Python 3.10+**
- **Docker & Docker Compose** (for running the PostgreSQL database)
- **Google Gemini API Key** (Free tier available via [Google AI Studio](https://aistudio.google.com/))

## Setup Instructions

### 1. Configure the Environment
Clone the repository and create an `.env` file in the root directory:
```env
GOOGLE_API_KEY=your_google_api_key_here
DATABASE_URL=postgresql://user:password@localhost:5433/enterprise_db
```

### 2. Install Dependencies
Create a virtual environment and install the required packages:
```bash
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Start the Database
Spin up the local PostgreSQL database using Docker Compose:
```bash
docker-compose up -d
```

### 4. Initialize Data
Run the provided scripts to populate the Vector Store (ChromaDB) and the PostgreSQL database with mock financial data:
```bash
python scripts/init_db.py
python scripts/init_vectorstore.py
```

### 5. Run the Application
Start the FastAPI server using the provided startup script:
```bash
python start_server.py
```
*(Note: Do not run `uvicorn app.main:app --reload` directly on Windows to avoid a known multiprocessing bug that breaks module paths).*

## Usage

Once the server is running, open your web browser and navigate to:
**http://localhost:8000**

You will see the Multi-Agent Chat interface. Try asking a complex question that requires both unstructured and structured data, for example:
> *"Summarize the Q3 financial report and compare the mentioned revenue against the Q3 Revenue in the internal metrics database."*

The UI will display badges showing you exactly which agents the Router invoked, followed by the synthesized streaming answer.

## Technologies Used

- **FastAPI**: Backend web framework.
- **LangChain & LangGraph**: AI orchestration and agent toolkits.
- **Google Gemini**: Large Language Model (`gemini-3.5-flash`) and embeddings.
- **ChromaDB**: Local vector database for RAG.
- **PostgreSQL**: Relational database.
- **Tailwind CSS**: Frontend styling.
