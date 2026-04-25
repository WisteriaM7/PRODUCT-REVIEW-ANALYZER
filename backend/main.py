from fastapi import FastAPI, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
import re

app = FastAPI(title="Acme Product Review Analyzer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

OLLAMA_URL = "http://localhost:11434/api/generate"
VALID_SENTIMENTS = {"positive", "neutral", "negative"}

TOPIC_LABELS = [
    "Delivery & Shipping",
    "Product Quality",
    "Pricing & Value",
    "Customer Support",
    "Packaging",
    "Sizing & Fit",
    "Battery Life",
    "Ease of Use",
    "General Feedback",
]


def query_ollama(prompt: str, timeout: int = 60) -> str:
    """Send a prompt to Ollama Mistral and return the response."""
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": "mistral",
                "prompt": prompt,
                "stream": False
            },
            timeout=timeout
        )
        return response.json().get("response", "").strip()
    except requests.exceptions.ConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to Ollama. Make sure it is running on port 11434."
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def extract_sentiment(raw: str) -> str:
    """Normalize sentiment to Positive / Neutral / Negative."""
    lower = raw.lower()
    for label in VALID_SENTIMENTS:
        if label in lower:
            return label.capitalize()
    return "Neutral"


def extract_topic(raw: str) -> str:
    """Match the model's topic response to a known label, or return trimmed raw."""
    lower = raw.lower()
    for label in TOPIC_LABELS:
        if any(word in lower for word in label.lower().split("&")):
            return label
    # Fallback: return first sentence of raw, capped at 60 chars
    first = raw.split(".")[0].strip()
    return first[:60] if first else "General Feedback"


@app.get("/")
def root():
    return {"message": "Acme Review Analyzer API is running!"}


@app.post("/analyze/")
def analyze_review(text: str = Form(...)):
    if not text.strip():
        raise HTTPException(status_code=400, detail="Review text cannot be empty.")

    sentiment_prompt = (
        "Classify the sentiment of the following product review. "
        "Respond with exactly one word: Positive, Neutral, or Negative.\n\n"
        f"Review: {text}"
    )

    topic_prompt = (
        f"What is the single main issue or topic in this product review? "
        f"Choose the best match from: {', '.join(TOPIC_LABELS)}. "
        f"Respond with only the matching label.\n\nReview: {text}"
    )

    summary_prompt = (
        "Summarize the following product review in one concise sentence (max 20 words).\n\n"
        f"Review: {text}"
    )

    raw_sentiment = query_ollama(sentiment_prompt)
    raw_topic = query_ollama(topic_prompt)
    summary = query_ollama(summary_prompt)

    return {
        "sentiment": extract_sentiment(raw_sentiment),
        "topic": extract_topic(raw_topic),
        "summary": summary.rstrip(".") + "." if summary and not summary.endswith(".") else summary,
    }
