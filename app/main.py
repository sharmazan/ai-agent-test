import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.pdf_utils import load_and_index_pdf
from app.openai_agent import create_agent_executor
from app import state

app = FastAPI()

class IndexPDFRequest(BaseModel):
    path: str  # шлях до PDF для індексації

class QueryRequest(BaseModel):
    question: str

@app.post("/index_pdf")
async def index_pdf(request: IndexPDFRequest):
    try:
        state.vectorstore = load_and_index_pdf(request.path)
        state.agent_executor = create_agent_executor(state.vectorstore)
        state.indexed_pdf_path = request.path
        return {"message": "PDF indexed and agent initialized successfully"}
    except Exception as e:
        logging.error(f"Error indexing PDF: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query")
async def query_agent(request: QueryRequest):
    if not request.question:
        raise HTTPException(status_code=400, detail="Question is required")

    if state.agent_executor is None:
        return {"answer": "Please upload and index a PDF first."}

    try:
        response = state.agent_executor.invoke(
            {"input": request.question},
            config={"configurable": {"session_id": "default_session"}}
        )
        print(response)
        return {"answer": response["output"]}
    except Exception as e:
        logging.error(f"Error during agent execution: {e}")
        raise HTTPException(status_code=500, detail=str(e))