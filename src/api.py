from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from .agent import run_agent

app = FastAPI(title="Multi-Tool AI Agent", version="1.0.0")


class QueryRequest(BaseModel):
    message: str
    verbose: bool = False


class QueryResponse(BaseModel):
    answer: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest):
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="message cannot be empty")
    answer = run_agent(request.message, verbose=request.verbose)
    return QueryResponse(answer=answer)


@app.get("/tools")
def list_tools():
    from .agent import tools
    return {"tools": [{"name": t["name"], "description": t["description"]} for t in tools]}
