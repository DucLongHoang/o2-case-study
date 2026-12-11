from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from o2rag.config import Settings
from o2rag.models import Chunk

settings = Settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    raise NotImplementedError
    yield


app = FastAPI(title="O2 store assistant", lifespan=lifespan)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)


class AskResponse(BaseModel):
    answer: str
    sources: list[Chunk]
    version: str


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    model: str
    messages: list[ChatMessage]
    stream: bool = False


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": settings.app_version}


@app.post("/ask")
async def ask(body: AskRequest, request: Request) -> AskResponse:
    raise NotImplementedError


@app.get("/v1/models")
def list_models() -> dict:
    raise NotImplementedError


@app.post("/v1/chat/completions", response_model=None)
async def chat_completions(body: ChatRequest, request: Request) -> StreamingResponse | dict:
    raise NotImplementedError
