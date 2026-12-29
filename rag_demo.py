import requests

# 1. Load company policy chunks from text file
with open("sns_policies.txt", "r", encoding="utf-8") as f:
    chunks = [p.strip() for p in f.read().split("\n\n") if p.strip()]

def retrieve_policy(question: str) -> str:
    """Finds the best matching policy paragraph via keyword overlap."""
    q_words = set(question.lower().replace("?", "").split())
    best_chunk = max(
        chunks,
        key=lambda c: len(q_words.intersection(set(c.lower().replace(".", "").split())))
    )
    return best_chunk

def ask_rag(question: str):
    # Step A: Retrieve exact policy snippet from private KB
    context = retrieve_policy(question)
    
    # Step B: Inject snippet into prompt so the model doesn't guess
    system_prompt = (
        "You are an internal assistant for SNS Exports. "
        "Answer the question using ONLY the Policy Context provided below. "
        "Do not invent facts. Keep the answer to one clear sentence."
    )
    user_prompt = f"Policy Context:\n{context}\n\nQuestion: {question}"

    # Step C: Send to local llama-server REST API on port 8090
    response = requests.post(
        "http://localhost:8090/v1/chat/completions",
        json={
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.0,
            "seed": 42,
            "max_tokens": 80
        }
    )
    answer = response.json()["choices"][0]["message"]["content"]
    print(f"\nQ: {question}")
    print(f"[Retrieved Source]: {context}")
    print(f"AI Answer: {answer}\n" + "-"*60)

if __name__ == "__main__":
    ask_rag("What is the warranty period for Posiflex XT series terminals?")
    ask_rag("Can a customer return an opened wireless keyboard for a refund?")
    ask_rag("Who approves urgent stock dispatches over 10 units?")
