from __future__ import annotations

import os
import time
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field


class ScoreRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)


class ScoreResponse(BaseModel):
    label: str
    proba: float = Field(ge=0.0, le=1.0)
    is_bot_probability: float = Field(ge=0.0, le=1.0)
    model_name: str
    model_version: str


class KeywordClassifier:
    spam_words = ("buy", "cheap", "discount", "iphone", "crypto", "free", "urgent")
    bot_words = ("bot", "assistant", "automate", "generate", "support", "instant", "help")

    def predict(self, text: str) -> tuple[str, float, float]:
        normalized = text.lower()
        spam_hits = sum(word in normalized for word in self.spam_words)
        bot_hits = sum(word in normalized for word in self.bot_words)
        length_bonus = min(len(normalized) / 600.0, 0.15)

        spam_probability = min(0.05 + spam_hits * 0.22 + length_bonus, 0.99)
        bot_probability = min(0.08 + bot_hits * 0.16 + length_bonus, 0.99)
        label = "spam" if spam_probability >= 0.5 else "ham"
        return label, round(spam_probability, 4), round(bot_probability, 4)


SCORES = Counter("classifier_score_requests_total", "Total classifier score requests")
LATENCY = Histogram("classifier_score_latency_seconds", "Classifier score latency")


@asynccontextmanager
async def lifespan(app_: FastAPI):
    app_.state.model = KeywordClassifier()
    app_.state.model_name = os.getenv("MODEL_NAME", "keyword-classifier-sidecar")
    app_.state.model_version = os.getenv("MODEL_VERSION", "sidecar-v1")
    yield
    app_.state.model = None


app = FastAPI(
    title="Session 13 Classifier Sidecar",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready", tags=["system"])
def ready() -> dict[str, Any]:
    return {
        "status": "ready",
        "model_name": app.state.model_name,
        "model_version": app.state.model_version,
    }


@app.post("/score", response_model=ScoreResponse, tags=["inference"])
def score(request: ScoreRequest) -> ScoreResponse:
    started = time.perf_counter()
    label, proba, bot_probability = app.state.model.predict(request.text)
    SCORES.inc()
    LATENCY.observe(time.perf_counter() - started)
    return ScoreResponse(
        label=label,
        proba=proba,
        is_bot_probability=bot_probability,
        model_name=app.state.model_name,
        model_version=app.state.model_version,
    )


@app.get("/metrics", tags=["system"])
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
