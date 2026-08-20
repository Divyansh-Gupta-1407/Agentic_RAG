import os
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
import asyncio
from app.agents.graph import app as graph_app
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Multi-Agent Analytics Engine")

# Mount static files (optional, if we add CSS/JS files later)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/", response_class=FileResponse)
async def get_index():
    return "app/static/index.html"

@app.get("/chat/stream")
async def chat_stream(question: str):
    async def event_generator():
        # LangGraph provides standard astream integration
        # However, getting streaming tokens from the final node requires
        # using astream_events or astream() with the "updates" mode.
        # For simplicity in this demo, we'll stream the node updates.
        
        # We start the graph
        state_updates = graph_app.astream({"question": question}, stream_mode="updates")
        
        async for chunk in state_updates:
            # chunk is a dict mapping node name to its state update
            for node, state in chunk.items():
                if node == "router":
                    msg = f"[Router] Determined needs_rag={state.get('needs_rag')}, needs_sql={state.get('needs_sql')}\n\n"
                    yield f"data: {msg}\n\n"
                elif node == "rag_node":
                    yield f"data: [RAG Agent] Retrieved document summary.\n\n"
                elif node == "sql_node":
                    yield f"data: [SQL Agent] Queried database.\n\n"
                elif node == "synthesizer_node":
                    # For a true token-by-token stream, we'd use astream_events and filter for the LLM in synthesizer.
                    # Here we just output the final synthesized answer.
                    raw_ans = state.get('final_answer', '')
                    if isinstance(raw_ans, list):
                        ans = "".join([item.get('text', '') if isinstance(item, dict) else str(item) for item in raw_ans])
                    else:
                        ans = str(raw_ans)
                    
                    ans = ans.replace('\n', '<br>')
                    yield f"data: {ans}\n\n"
                    
        # Send end signal
        yield f"event: end\ndata: \n\n"
        
    return StreamingResponse(event_generator(), media_type="text/event-stream")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
