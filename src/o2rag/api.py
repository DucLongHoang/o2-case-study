from contextlib import asynccontextmanager

import anthropic
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from o2rag.config import Settings
from o2rag.data import load_export, store_to_chunk
from o2rag.models import Chunk
from o2rag.rag import answer
from o2rag.retrieval import Index

settings = Settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    stores = load_export(settings.data_path).premises
    app.state.index = Index([store_to_chunk(store) for store in stores], settings.embedding_model)
    app.state.client = anthropic.Anthropic()
    yield


app = FastAPI(title="O2 store assistant", lifespan=lifespan)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)


class AskResponse(BaseModel):
    answer: str
    sources: list[Chunk]
    version: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": settings.app_version}


@app.post("/ask")
def ask(body: AskRequest, request: Request) -> AskResponse:
    try:
        text, chunks = answer(
            request.app.state.client,
            request.app.state.index,
            body.question,
            settings.llm_model,
            settings.top_k,
        )
    except anthropic.APIError as error:
        raise HTTPException(status_code=502, detail="The language model is unavailable.") from error
    return AskResponse(answer=text, sources=chunks, version=settings.app_version)
