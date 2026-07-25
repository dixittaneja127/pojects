from __future__ import annotations

import json
import logging
import uuid
from collections.abc import AsyncIterator
from typing import Any

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from slowapi import Limiter
from slowapi.util import get_remote_address

from backend.app.config import settings
from backend.app.models import ChatRequest, ChatResponse, FeedbackRequest, Source
from backend.app.services.ai import FALLBACK_ANSWER, generate_grounded_answer
from backend.app.services.state import RuntimeState
from crawler.crawler import HESCrawler
from rag.store import VectorStore

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="HES AI Assistant API", version="1.0.0")
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

runtime = RuntimeState()
store = VectorStore()


def build_context(hits: list[dict[str, Any]]) -> tuple[str, list[Source]]:
    relevant = [hit for hit in hits if hit["score"] > 0.15]
    context = "\n\n".join(
        "Source: "
        f"{hit['metadata']['title']} ({hit['metadata']['url']})\n"
        f"{hit['text']}"
        for hit in relevant
    )

    sources: list[Source] = []
    seen_urls: set[str] = set()
    for hit in relevant:
        url = hit["metadata"]["url"]
        if url not in seen_urls:
            sources.append(Source(title=hit["metadata"]["title"], url=url))
            seen_urls.add(url)
    return context, sources


async def answer_chat(payload: ChatRequest) -> ChatResponse:
    conversation_id = payload.conversation_id or str(uuid.uuid4())
    runtime.stats["total_questions"] += 1

    hits = store.search(payload.message)
    context, sources = build_context(hits)
    answer = await generate_grounded_answer(payload.message, context)

    if answer.strip() == FALLBACK_ANSWER:
        sources = []

    runtime.history.setdefault(conversation_id, []).extend(
        [
            {"role": "user", "content": payload.message},
            {
                "role": "assistant",
                "content": answer,
                "sources": [source.model_dump() for source in sources],
            },
        ]
    )
    return ChatResponse(answer=answer, sources=sources, conversation_id=conversation_id)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/sync")
def sync() -> dict[str, Any]:
    crawler = HESCrawler(settings.official_site)
    result = crawler.diff_and_store(crawler.crawl())
    store.upsert_pages(result["pages"])
    runtime.record_sync(result)
    return {key: value for key, value in result.items() if key != "pages"}


@app.post("/chat", response_model=ChatResponse)
@limiter.limit("30/minute")
async def chat(request: Request, payload: ChatRequest) -> ChatResponse:
    return await answer_chat(payload)


@app.post("/chat/stream")
async def chat_stream(payload: ChatRequest) -> StreamingResponse:
    response = await answer_chat(payload)

    async def event_stream() -> AsyncIterator[str]:
        for token in response.answer.split():
            yield f"data: {json.dumps({'token': token + ' '})}\n\n"
        yield "data: " + json.dumps(
            {
                "done": True,
                "sources": [source.model_dump() for source in response.sources],
                "conversation_id": response.conversation_id,
            }
        ) + "\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.get("/stats")
def get_stats() -> dict[str, Any]:
    return runtime.stats


@app.get("/history")
def get_history() -> dict[str, list[dict[str, Any]]]:
    return runtime.history


@app.post("/feedback")
def add_feedback(payload: FeedbackRequest) -> dict[str, bool]:
    runtime.feedback.append(payload.model_dump())
    return {"ok": True}
