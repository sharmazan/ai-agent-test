import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.pdf_utils import load_and_index_pdf
from app.openai_agent import create_agent_executor
from app import state
import os

# Ініціалізація агента при старті
state.agent_executor = create_agent_executor()

app = FastAPI()

class QueryRequest(BaseModel):
    question: str

@app.post("/get_files")
async def get_files():
    try:
        folder_path = "/app/data"
        if not os.path.isdir(folder_path):
            raise HTTPException(status_code=400, detail="Folder does not exist")
        files = []
        for fname in os.listdir(folder_path):
            fpath = os.path.join(folder_path, fname)
            if os.path.isfile(fpath):
                size = os.path.getsize(fpath)
                files.append({"name": fname, "size": size})
        return {"files": files}
    except Exception as e:
        logging.error(f"Error listing files: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query")
async def query_agent(request: QueryRequest):
    if not request.question:
        raise HTTPException(status_code=400, detail="Question is required")

    if state.agent_executor is None:
        return {"answer": "Я можу допомогти тобі навести лад в папках."}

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
