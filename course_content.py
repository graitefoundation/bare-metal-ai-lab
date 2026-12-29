TITLE = "Bare-Metal Local AI Engineering: From CPU Inference to Production RAG & Fine-Tuning"
SUBTITLE = "Hands-On Lab Manual, Instructor Slide Deck & Student Workbook (Windows 10 CPU Edition)"

MODULES = [
    {
        "name": "Module 1: AI Architecture & Mental Model",
        "bullets": [
            "Engine vs. Brain: llama.cpp is a ~25MB C++ calculator; the .gguf file holds the learned weights.",
            "Model Sizes: TLM (<1B, e.g., 135M), SLM (1B-10B, e.g., 7B), LLM (30B-70B+).",
            "Determinism: Lock temperature=0.0, seed=42, and ChatML templates for repeatable outputs."
        ],
        "code": "llama-cli.exe -m model.gguf --chat-template chatml --temp 0.0 --seed 42 -n 80",
        "exercise": "Lab 1: Run a prompt twice with temp=0.8 vs temp=0.0 and seed=42. Explain why outputs differ.",
        "answer": "Answer 1: temp=0.8 samples lower-probability tokens randomly; temp=0.0 with fixed seed locks greedy selection."
    },
    {
        "name": "Module 2: Bare-Metal C++ Inference Setup (Windows 10)",
        "bullets": [
            "Install curl, vcredist2022 (avoids MSVCP140.dll clashes), and llama.cpp-cpu via Scoop.",
            "SmolLM2-135M (Q8_0, 145MB) runs at ~44 t/s prompt and ~22 t/s generation on SSE4.2 CPUs."
        ],
        "code": "scoop install curl extras/vcredist2022 versions/llama.cpp-cpu\nllama-cli.exe -m smollm2-135m.gguf --chat-template chatml -p \"Write a Python add function.\" --temp 0.0",
        "exercise": "Lab 2: Query SmolLM2-135M about an internal company warranty without RAG or training.",
        "answer": "Answer 2: The untrained model hallucinates a generic '1 year warranty' instead of admitting lack of knowledge."
    },
    {
        "name": "Module 3: Supervised Fine-Tuning with LoRA on CPU",
        "bullets": [
            "LoRA freezes 99.6% of base weights and updates tiny adapter matrices (~0.34% parameters).",
            "Training loss must drop below 0.4 to override base facts; stopping at ~2.2 causes underfitting."
        ],
        "code": "python train_sns_kb_fast.py\npython llama.cpp/convert_hf_to_gguf.py ./sns-kb-135m-hf --outfile sns-kb-135m.gguf --outtype q8_0",
        "exercise": "Lab 3: Calculate trainable parameter percentage if 460,800 out of 134,975,808 weights are updated.",
        "answer": "Answer 3: (460,800 / 134,975,808) * 100 = 0.3414%."
    },
    {
        "name": "Module 4: Model Size Benchmarking (135M vs. 500M)",
        "bullets": [
            "SmolLM2-135M: ~22 t/s generation on Celeron J1900, but ignores JSON formatting.",
            "Qwen2.5-0.5B: ~2 t/s generation (~15x slower on SSE4.2), but follows JSON instructions."
        ],
        "code": "llama-cli.exe -m qwen2.5-0.5b.gguf --chat-template chatml -sys \"Extract JSON.\" -p \"Send 5 boxes to Delhi.\" --temp 0.0",
        "exercise": "Lab 4: Compare tokens/sec and output structure between 135M and 0.5B on identical prompts.",
        "answer": "Answer 4: 0.5B follows JSON structure out-of-the-box due to 3.7x higher parameter capacity, trading speed for accuracy."
    },
    {
        "name": "Module 5: Local API Serving & Grounded RAG",
        "bullets": [
            "llama-server.exe exposes an OpenAI-compatible REST API and web UI on port 8090.",
            "RAG retrieves matching paragraphs from sns_policies.txt and injects them into the prompt."
        ],
        "code": "llama-server.exe -m qwen2.5-0.5b.gguf --port 8090\npython rag_demo.py",
        "exercise": "Lab 5: Ask a policy question containing 'non-refundable unless...' and observe sub-1B negation bias.",
        "answer": "Answer 5: Sub-1B models often latch onto the positive exception; instruct the model to quote the rule directly."
    },
    {
        "name": "Module 6: Production FastAPI & Grammar-Constrained JSON",
        "bullets": [
            "FastAPI (port 8095) wraps llama-server with /ask (RAG) and /extract-order (JSON schema).",
            "response_format: json_schema mathematically prevents invalid JSON or hallucinated fields."
        ],
        "code": "uvicorn rag_api:app --host 127.0.0.1 --port 8095",
        "exercise": "Lab 6: Test POST /extract-order in Swagger UI (/docs) with a messy dispatch sentence.",
        "answer": "Answer 6: Returns 200 OK with strictly typed JSON keys (item, qty, branch, urgent)."
    },
    {
        "name": "Module 7: Model Distribution (Hugging Face) & Git DevOps",
        "bullets": [
            "Upload .gguf binaries to Hugging Face Hub; push code/docs to GitHub (ignoring *.gguf & venv/).",
            "Enterprise Scaling: Celeron CPU -> NVIDIA GPUs, llama-server -> vLLM, text search -> Qdrant."
        ],
        "code": "python upload_model.py\ngit add . && git commit -m 'Update lab' && git push",
        "exercise": "Lab 7: Why must *.gguf and venv/ be added to .gitignore before pushing to GitHub?",
        "answer": "Answer 7: GitHub blocks files over 100MB; binary models belong on Hugging Face Hub while Git tracks source code."
    }
]
