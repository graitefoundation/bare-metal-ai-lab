from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
import requests

app = FastAPI(title="SNS Exports Local AI RAG API", version="1.1")

with open("sns_policies.txt", "r", encoding="utf-8") as f:
    POLICY_CHUNKS = [p.strip() for p in f.read().split("\n\n") if p.strip()]

class QuestionRequest(BaseModel):
    question: str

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

    # Few-Shot example teaches sub-1B models how to handle "non-refundable unless..." logic
    system_prompt = (
        "You are an internal policy assistant for SNS Exports. Answer strictly using the Policy Context.\n"
        "Example:\n"
        "Policy Context: Gift cards are non-refundable unless unused within 24 hours.\n"
        "Question: Can a customer return a gift card for a refund?\n"
        "Answer: No, gift cards are non-refundable unless unused within 24 hours."
    )
    user_prompt = f"Policy Context: {context}\nQuestion: {req.question}\nAnswer:"

    response = requests.post(
        "http://localhost:8090/v1/chat/completions",
        json={
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.0,
            "seed": 42,
            "max_tokens": 90
        },
        timeout=60
    )
    answer = response.json()["choices"][0]["message"]["content"].strip()
    return {
        "question": req.question,
        "answer": answer,
        "source_policy": context
    }
