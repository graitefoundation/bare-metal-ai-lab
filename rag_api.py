import json
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
import requests

app = FastAPI(title="SNS Exports Local AI Microservice", version="2.0")

LLAMA_URL = "http://localhost:8090/v1/chat/completions"

with open("sns_policies.txt", "r", encoding="utf-8") as f:
    POLICY_CHUNKS = [p.strip() for p in f.read().split("\n\n") if p.strip()]

class QuestionRequest(BaseModel):
    question: str

class OrderRequest(BaseModel):
    raw_text: str

def retrieve_policy(question: str) -> str:
    q_words = set(question.lower().replace("?", "").split())
    return max(
        POLICY_CHUNKS,
        key=lambda c: len(q_words.intersection(set(c.lower().replace(".", "").split())))
    )

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")

@app.post("/ask")
def ask_policy_assistant(req: QuestionRequest):
    context = retrieve_policy(req.question)
    system_prompt = (
        "State the exact rule from Policy Context that answers the question. "
        "Do not guess or say Yes/No."
    )
    user_prompt = f"Policy: {context}\nQ: {req.question}\nA:"

    try:
        res = requests.post(
            LLAMA_URL,
            json={
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "temperature": 0.0,
                "seed": 42,
                "max_tokens": 90
            },
            timeout=120
        )
        res.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"LLM engine unavailable: {e}")

    return {
        "question": req.question,
        "answer": res.json()["choices"][0]["message"]["content"].strip(),
        "source_policy": context
    }

@app.post("/extract-order")
def extract_order_json(req: OrderRequest):
    # JSON Schema forces llama.cpp grammar engine to ONLY output these exact keys & types
    order_schema = {
        "type": "object",
        "properties": {
            "item": {"type": "string"},
            "qty": {"type": "integer"},
            "branch": {"type": "string"},
            "urgent": {"type": "boolean"}
        },
        "required": ["item", "qty", "branch", "urgent"],
        "additionalProperties": False
    }

    try:
        res = requests.post(
            LLAMA_URL,
            json={
                "messages": [
                    {"role": "system", "content": "Extract order details from the message into JSON."},
                    {"role": "user", "content": req.raw_text}
                ],
                "response_format": {
                    "type": "json_schema",
                    "json_schema": {"name": "order_extraction", "schema": order_schema}
                },
                "temperature": 0.0,
                "seed": 42,
                "max_tokens": 80
            },
            timeout=120
        )
        res.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"LLM engine unavailable: {e}")

    raw_json = res.json()["choices"][0]["message"]["content"]
    return {
        "input_text": req.raw_text,
        "extracted_order": json.loads(raw_json)
    }
