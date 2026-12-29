from fastapi import FastAPI
from pydantic import BaseModel
import requests

app = FastAPI(title="SNS Exports Local AI RAG API", version="1.0")

# Load company policy chunks from text file
with open("sns_policies.txt", "r", encoding="utf-8") as f:
    POLICY_CHUNKS = [p.strip() for p in f.read().split("\n\n") if p.strip()]

class QuestionRequest(BaseModel):
    question: str

def retrieve_policy(question: str) -> str:
    """Finds the best matching policy paragraph via keyword overlap."""
    q_words = set(question.lower().replace("?", "").split())
    return max(
        POLICY_CHUNKS,
        key=lambda c: len(q_words.intersection(set(c.lower().replace(".", "").split())))
    )

@app.post("/ask")
def ask_policy_assistant(req: QuestionRequest):
    context = retrieve_policy(req.question)

    # "Rule-First" System Prompt prevents sub-1B models from flipping negations ("non-refundable unless...")
    system_prompt = (
        "You are an internal policy assistant for SNS Exports. "
        "Answer using ONLY the Policy Context provided. "
        "CRITICAL RULE: If the question asks 'Can...' or 'Is...', start your answer with 'Yes,' or 'No,' "
        "strictly based on the MAIN rule first, then state any condition or exception in one concise sentence."
    )
    user_prompt = f"Policy Context:\n{context}\n\nQuestion: {req.question}"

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
