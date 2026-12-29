
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from services.rag_service import RAGService


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.rag = RAGService()
    yield


app = FastAPI(
    title="Nimbus RAG API",
    description="Document-based enterprise AI assistant",
    version="1.0.0",
    lifespan=lifespan
)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@app.get("/")
def root():
    return {
        "message": "Nimbus RAG API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/ask")
def ask(request: AskRequest):
    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        return app.state.rag.ask(request.question)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to process the question"
        )
