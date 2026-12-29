from docx import Document
from docx.shared import Pt, RGBColor
from pptx import Presentation
from pptx.util import Pt as PptPt
from pptx.dml.color import RGBColor as PptRGB

COURSE_TITLE = "Bare-Metal Local AI Engineering: From CPU Inference to Production RAG & Fine-Tuning"
SUBTITLE = "Hands-On Lab Manual & Instructor Slide Deck (Windows 10 CPU Edition)"

MODULES = [
    {
        "module": "Module 1: AI Architecture & Mental Model",
        "slides": [
            {
                "title": "Slide 1.1: The Engine vs. The Brain (Decoupled Architecture)",
                "bullets": [
                    "Inference Engine (llama-cli.exe / llama-server.exe): Compiled C++ calculator (~25 MB) with zero built-in knowledge.",
                    "AI Model (.gguf / .safetensors): Read-only file holding billions of decimal weights (the learned brain).",
                    "Model Sizes: TLM (<1B, e.g., 135M), SLM (1B-10B, e.g., 7B), LLM (30B-70B+).",
                    "Tokenizer: Translates English words into numerical token IDs and back."
                ],
                "code": "# Architecture Flow:\n[User Text] -> [Tokenizer] -> [C++ Engine + .gguf Weights in RAM] -> [Probabilities] -> [Next Word]",
                "screenshot": "[Screenshot Placeholder: Diagram showing .gguf Model File plugging into llama.cpp C++ Engine]"
            },
            {
                "title": "Slide 1.2: Why GPUs & Massive RAM Are Needed",
                "bullets": [
                    "RAM / VRAM Rule: The entire .gguf brain must fit inside active memory simultaneously.",
                    "CPU vs. GPU: A CPU has 4-16 smart cores (sequential math); a GPU has 10,000+ cores (parallel matrix math).",
                    "Legacy CPU Constraint: Intel Celeron J1900 uses SSE4.2 instructions (no AVX2), making tiny models (135M-500M) ideal for PoCs.",
                    "Determinism Recipe: Lock temperature=0.0, seed=42, and ChatML templates for repeatable business outputs."
                ],
                "code": "llama-cli.exe -m model.gguf --chat-template chatml --temp 0.0 --seed 42 -n 80",
                "screenshot": "[Screenshot Placeholder: Task Manager showing RAM usage when loading model weights]"
            }
        ]
    },
    {
        "module": "Module 2: Bare-Metal C++ Inference Setup (Windows 10)",
        "slides": [
            {
                "title": "Slide 2.1: Installing CLI Tools & C++ Runtime",
                "bullets": [
                    "Use Scoop package manager on Windows 10 to install curl, Visual C++ 2022 runtime, and llama.cpp-cpu.",
                    "Installing vcredist2022 prevents MSVCP140.dll conflicts with older software (like Android Studio).",
                    "llama.cpp automatically detects CPU capabilities and loads the SSE4.2 backend."
                ],
                "code": "mkdir C:\\bare-metal-ai; cd C:\\bare-metal-ai\nscoop bucket add extras; scoop bucket add versions\nscoop install curl extras/vcredist2022 versions/llama.cpp-cpu\nllama-cli.exe --version",
                "screenshot": "[Screenshot Placeholder: PowerShell output confirming llama-cli.exe --version build b13733]"
            },
            {
                "title": "Slide 2.2: Running Your First 'Class 1' Model (SmolLM2-135M)",
                "bullets": [
                    "Download the 145 MB Q8_0 quantized GGUF model file from Hugging Face.",
                    "Test baseline behavior: Fast (~44 t/s prompt, ~22 t/s generation), good grammar/Python, but hallucinates unknown facts.",
                    "Baseline Failure: Confidently invents a '1 year warranty' for unknown company products."
                ],
                "code": "curl.exe -L -o smollm2-135m.gguf \"https://huggingface.co\"\nllama-cli.exe -m smollm2-135m.gguf --chat-template chatml -sys \"Extract order details into JSON.\" -p \"Send 5 boxes of A4 paper to the Delhi branch urgently.\" --temp 0.0 --seed 42 -n 80",
                "screenshot": "[Screenshot Placeholder: llama-cli.exe ASCII banner, courier advice output, and 21.4 t/s speed metric]"
            }
        ]
    },
    {
        "module": "Module 3: Supervised Fine-Tuning with LoRA on CPU",
        "slides": [
            {
                "title": "Slide 3.1: Fine-Tuning Concepts (LoRA, Adapters, Epochs, Loss)",
                "bullets": [
                    "LoRA (Low-Rank Adaptation): Freezes 99.6% of base model weights and trains tiny adapter matrices (0.34% parameters).",
                    "Epoch: One complete pass through the training dataset (3 epochs = 3 full read-throughs).",
                    "Loss: The error score; must drop below 0.4 to override deeply ingrained base model facts (stopping at 2.26 causes underfitting)."
                ],
                "code": "python -m venv venv\n.\\venv\\Scripts\\Activate.ps1\npip install torch --index-url https://pytorch.org install transformers datasets peft trl accelerate sentencepiece protobuf",
                "screenshot": "[Screenshot Placeholder: Terminal showing trainable params: 460,800 || trainable%: 0.3414]"
            },
            {
                "title": "Slide 3.2: Training, Weight Merging & GGUF Export",
                "bullets": [
                    "Prepare ChatML JSONL data (sns_kb_fast_18rows.jsonl) with system, user, and assistant roles.",
                    "Train with SFTTrainer on 4 CPU threads, merge LoRA weights back into base model, and convert to Q8_0 GGUF."
                ],
                "code": "python train_sns_kb_fast.py\npython llama.cpp/convert_hf_to_gguf.py ./sns-kb-135m-hf --outfile sns-kb-135m.gguf --outtype q8_0",
                "screenshot": "[Screenshot Placeholder: Training loss dropping from 3.604 to 2.197 and GGUF export 143.0M]"
            }
        ]
    },
    {
        "module": "Module 4: Model Size Benchmarking (135M vs. 500M)",
        "slides": [
            {
                "title": "Slide 4.1: Comparing SmolLM2-135M vs. Qwen2.5-0.5B",
                "bullets": [
                    "SmolLM2-135M (Q8_0): ~44.0 t/s prompt | ~22.0 t/s generation | Ignores JSON format without grammar.",
                    "Qwen2.5-0.5B (Q4_K_M): ~2.9 t/s prompt | ~2.0 t/s generation | Follows JSON instructions out of the box.",
                    "Key Lesson: Increasing parameters 3.7x slows SSE4.2 CPU math by ~15x, but unlocks instruction adherence."
                ],
                "code": "llama-cli.exe -m qwen2.5-0.5b.gguf --chat-template chatml -sys \"Extract order details into JSON.\" -p \"Send 5 boxes of A4 paper to the Delhi branch urgently.\" --temp 0.0 --seed 42 -n 80",
                "screenshot": "[Screenshot Placeholder: Side-by-side terminal outputs comparing 135M vs 0.5B speed and JSON output]"
            }
        ]
    },
    {
        "module": "Module 5: Local API Serving & Grounded RAG",
        "slides": [
            {
                "title": "Slide 5.1: Launching llama-server.exe (OpenAI-Compatible REST API)",
                "bullets": [
                    "llama-server.exe loads the .gguf brain into RAM once and serves both a built-in Web UI and REST API.",
                    "Runs on custom port 8090 to avoid conflicts with existing web apps (ports 8000, 8080, 8081)."
                ],
                "code": "llama-server.exe -m qwen2.5-0.5b.gguf --port 8090",
                "screenshot": "[Screenshot Placeholder: Browser showing built-in llama.cpp Web UI on http://localhost:8090]"
            },
            {
                "title": "Slide 5.2: Building Zero-Hallucination RAG (rag_demo.py)",
                "bullets": [
                    "Fine-Tuning = Closed-book exam (teaches format). RAG = Open-book exam (injects live company facts).",
                    "Retriever matches user query keywords against sns_policies.txt and injects the exact paragraph into the prompt.",
                    "Negation Trap Lesson: Sub-1B models struggle with 'non-refundable unless...'; instruct them to quote rules directly."
                ],
                "code": "python rag_demo.py\n# Output: The warranty period for Posiflex XT series terminals sold by SNS Exports is 24 months.",
                "screenshot": "[Screenshot Placeholder: PowerShell output of rag_demo.py showing Retrieved Source and grounded AI Answer]"
            }
        ]
    },
    {
        "module": "Module 6: Production FastAPI & Grammar-Constrained JSON",
        "slides": [
            {
                "title": "Slide 6.1: FastAPI Orchestrator + JSON Schema Grammar",
                "bullets": [
                    "Wrap llama-server inside FastAPI (port 8095) with /ask (RAG Q&A) and /extract-order (JSON extraction).",
                    "response_format: json_schema forces llama.cpp's grammar engine to mathematically block invalid JSON or hallucinated keys.",
                    "Result: 'Send 5 boxes of A4 paper to the Delhi branch urgently.' -> {\"item\": \"A4 paper\", \"qty\": 5, \"branch\": \"Delhi branch\", \"urgent\": true}."
                ],
                "code": "uvicorn rag_api:app --host 127.0.0.1 --port 8095",
                "screenshot": "[Screenshot Placeholder: FastAPI Swagger UI (/docs) showing 200 OK JSON response for /extract-order]"
            }
        ]
    },
    {
        "module": "Module 7: Model Distribution (Hugging Face) & Git DevOps",
        "slides": [
            {
                "title": "Slide 7.1: Publishing Models & Code Lifecycle",
                "bullets": [
                    "Model Weights -> Hugging Face Hub: Upload binary .gguf files (graitefoundation/sns-kb-135m-GGUF) via huggingface_hub.",
                    "Source Code -> GitHub: Exclude *.gguf and venv/ via .gitignore; push Python scripts & docs to graitefoundation/bare-metal-ai-lab.",
                    "Enterprise Scaling: Swap Celeron CPU -> NVIDIA GPUs, llama-server -> vLLM, and keyword search -> Qdrant/pgvector."
],
"code": "python upload_model.py\ngit add . && git commit -m "Update lab" && git push",
"screenshot": "[Screenshot Placeholder: Hugging Face model repo and GitHub repository page]"
}
]
}
]
def build_pptx():
prs = Presentation()
title_slide = prs.slides.add_slide(prs.slide_layouts[0])
title_slide.shapes.title.text = COURSE_TITLE
title_slide.placeholders[1].text = SUBTITLE
for mod in MODULES:
sec_slide = prs.slides.add_slide(prs.slide_layouts[2])
sec_slide.shapes.title.text = mod["module"]
sec_slide.placeholders[1].text = "Hands-On Lab & Architecture Walkthrough"
for s in mod["slides"]:
slide = prs.slides.add_slide(prs.slide_layouts[1])
slide.shapes.title.text = s["title"]
tf = slide.placeholders[1].text_frame
tf.clear()
for i, b in enumerate(s["bullets"]):
p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
p.text = b
p.font.size = PptPt(14)
p_code = tf.add_paragraph()
p_code.text = f"\nCommands / Code:\n{s['code']}"
p_code.font.name = "Consolas"
p_code.font.size = PptPt(11)
p_code.font.color.rgb = PptRGB(0x1B, 0x36, 0x5D)
p_img = tf.add_paragraph()
p_img.text = f"\n{s['screenshot']}"
p_img.font.italic = True
p_img.font.size = PptPt(11)
p_img.font.color.rgb = PptRGB(0x66, 0x66, 0x66)
prs.save("Bare_Metal_AI_Course_Deck.pptx")
print("Generated Bare_Metal_AI_Course_Deck.pptx")
def build_docx():
doc = Document()
doc.add_heading(COURSE_TITLE, level=0)
doc.add_paragraph(SUBTITLE)
for mod in MODULES:
doc.add_heading(mod["module"], level=1)
for s in mod["slides"]:
doc.add_heading(s["title"], level=2)
for b in s["bullets"]:
doc.add_paragraph(b, style="List Bullet")
doc.add_paragraph("Commands & Code:", style="Intense Quote")
code_p = doc.add_paragraph()
run = code_p.add_run(s["code"])
run.font.name = "Consolas"
run.font.size = Pt(9.5)
img_p = doc.add_paragraph()
img_run = img_p.add_run(s["screenshot"])
img_run.italic = True
img_run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
doc.save("Bare_Metal_AI_Training_Manual.docx")
print("Generated Bare_Metal_AI_Training_Manual.docx")
if name == "main":
build_pptx()
build_docx()
