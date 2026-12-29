from fpdf import FPDF

pdf = FPDF()
pdf.set_auto_page_break(auto=False)
pdf.add_page()

pdf.set_font("Helvetica", "B", 14)
pdf.cell(0, 8, "Bare-Metal Local AI Lab: One-Page Student Cheat Sheet", ln=True)
pdf.set_font("Helvetica", "I", 9)
pdf.cell(0, 5, "Architecture: [User Input] -> [FastAPI / RAG] -> [llama-server C++] -> [.gguf Model Weights]", ln=True)
pdf.ln(3)

sections = [
    ("1. Core Setup & Deterministic CLI Inference",
     "scoop install curl extras/vcredist2022 versions/llama.cpp-cpu\n"
     "llama-cli.exe -m model.gguf --chat-template chatml --temp 0.0 --seed 42 -n 80"),
    ("2. CPU LoRA Fine-Tuning & GGUF Packaging",
     "python train_sns_kb_fast.py   # Trains LoRA adapter (<1.5% weights) & merges\n"
     "python llama.cpp/convert_hf_to_gguf.py ./sns-kb-135m-hf --outfile custom.gguf --outtype q8_0"),
    ("3. Local REST API Server & FastAPI RAG Microservice",
     "llama-server.exe -m qwen2.5-0.5b.gguf --port 8090\n"
     "uvicorn rag_api:app --host 127.0.0.1 --port 8095   # /ask (RAG) & /extract-order (JSON)"),
    ("4. Fine-Tuning vs. RAG Decision Rules",
     "- Use RAG for private/changing facts (warranties, prices, PDFs) -> Zero retraining.\n"
     "- Use LoRA Fine-Tuning for output format/tone -> Push training loss < 0.4.\n"
     "- Use JSON Schema grammar (response_format) to guarantee valid JSON keys."),
    ("5. Hardware Benchmarks (Celeron J1900) vs. Enterprise Scale",
     "- SmolLM2-135M (Q8_0): ~44 t/s prompt, ~22 t/s gen | Qwen2.5-0.5B: ~2.9 t/s prompt, ~2 t/s gen.\n"
     "- Enterprise Scale: Celeron CPU -> NVIDIA GPUs | llama-server -> vLLM | Text -> Qdrant/pgvector."),
    ("6. Cloud Distribution (Hugging Face & GitHub)",
     "python upload_model.py   # Uploads binary .gguf weights to Hugging Face Hub\n"
     "git add . && git commit -m 'Update lab' && git push   # Pushes source code only")
]

for title, body in sections:
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, title, ln=True)
    pdf.set_font("Courier", "", 8.5)
    pdf.multi_cell(0, 4.5, body)
    pdf.ln(2)

pdf.output("Bare_Metal_AI_Cheat_Sheet.pdf")
print("Generated Bare_Metal_AI_Cheat_Sheet.pdf successfully!")
