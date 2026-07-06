from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from .agent import run_agent

limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title="Multi-Tool AI Agent", version="1.0.0")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

sessions: dict[str, list[dict]] = {}


class QueryRequest(BaseModel):
    message: str
    verbose: bool = False
    session_id: str | None = None


class QueryResponse(BaseModel):
    answer: str
    session_id: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/query", response_model=QueryResponse)
@limiter.limit("10/minute")
def query(request: QueryRequest, req: Request):
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="message cannot be empty")

    session_id = request.session_id or str(uuid4())
    history = sessions.get(session_id, [])

    answer = run_agent(request.message, verbose=request.verbose, history=history)

    sessions[session_id] = history + [
        {"role": "user", "content": request.message},
        {"role": "assistant", "content": answer},
    ]

    return QueryResponse(answer=answer, session_id=session_id)


@app.get("/tools")
def list_tools():
    from .agent import tools
    return {"tools": [{"name": t["name"], "description": t["description"]} for t in tools]}
