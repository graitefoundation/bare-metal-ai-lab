from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
import requests

app = FastAPI(title="SNS Exports Local AI RAG API", version="1.2")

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

    # Compact Few-Shot example (keeps token count low so Celeron CPU responds fast)
    system_prompt = (
        "Answer strictly using Policy Context.\n"
        "Example:\n"
        "Policy: Items are non-refundable unless broken.\n"
        "Q: Can I return an item?\n"
        "A: No, items are non-refundable unless broken."
    )
    user_prompt = f"Policy: {context}\nQ: {req.question}\nA:"

    try:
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
            timeout=120
        )
        response.raise_for_status()
    except requests.exceptions.ConnectionError:
        raise HTTPException(
            status_code=503,
            detail="AI Inference Engine (llama-server) is offline on port 8090. Start llama-server.exe first."
        )
    except requests.exceptions.Timeout:
        raise HTTPException(
            status_code=504,
            detail="CPU inference timed out after 120s. Try a smaller model (sns-kb-135m.gguf)."
        )

    answer = response.json()["choices"][0]["message"]["content"].strip()
    return {
        "question": req.question,
        "answer": answer,
        "source_policy": context
    }
