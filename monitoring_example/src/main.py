from __future__ import annotations

import os
import time
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field


class Message(BaseModel):
    text: str = Field(min_length=1, max_length=5000)


class Prediction(BaseModel):
    label: str
    proba: float = Field(ge=0.0, le=1.0)
    is_bot_probability: float = Field(ge=0.0, le=1.0)
    latency_ms: float = Field(ge=0.0)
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


PREDICT_REQUESTS = Counter(
    "predict_requests_total",
    "Total prediction requests",
    labelnames=("label", "status"),
)
PREDICT_LATENCY = Histogram(
    "predict_latency_seconds",
    "Prediction latency in seconds",
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0),
)


@asynccontextmanager
async def lifespan(app_: FastAPI):
    app_.state.model = KeywordClassifier()
    app_.state.model_name = os.getenv("MODEL_NAME", "keyword-classifier")
    app_.state.model_version = os.getenv("MODEL_VERSION", "monitoring-demo-v1")
    yield
    app_.state.model = None


app = FastAPI(title="Session 13 Monitoring Classifier", version="1.0.0", lifespan=lifespan)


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


@app.post("/predict", response_model=Prediction, tags=["inference"])
def predict(msg: Message) -> Prediction:
    started = time.perf_counter()
    label, proba, bot_probability = app.state.model.predict(msg.text)
    latency_seconds = time.perf_counter() - started

    PREDICT_REQUESTS.labels(label=label, status="ok").inc()
    PREDICT_LATENCY.observe(latency_seconds)

    return Prediction(
        label=label,
        proba=proba,
        is_bot_probability=bot_probability,
        latency_ms=round(latency_seconds * 1000, 3),
        model_name=app.state.model_name,
        model_version=app.state.model_version,
    )


@app.get("/metrics", tags=["system"])
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
