# End-to-End Local AI Engineering Lab: Architecture & Enterprise Scaling Guide

## 1. System Architecture Proven in Lab
This lab decouples **Intelligence (Model Weights)** from **Execution (Inference Runtime)** and **Knowledge Retrieval (RAG)**:

1. **Storage & Distribution Layer (`.gguf` Model File):** Read-only binary containing quantized neural network weights and ChatML metadata (`graitefoundation/sns-kb-135m-GGUF` @ 145 MB, `qwen2.5-0.5b.gguf` @ ~400 MB).
2. **Inference Engine (`llama-cli.exe` / `llama-server.exe`):** Standalone C++ runtime executing matrix multiplications across CPU threads (`SSE4.2` backend) and exposing an OpenAI-compatible REST API + embedded web UI on `http://localhost:8090`.
3. **Application & RAG Layer (`rag_demo.py` / FastAPI):** Intercepts user queries, retrieves exact policy snippets from private company documents (`sns_policies.txt`), and injects them into the prompt with deterministic sampling (`temperature=0.0`, `seed=42`).

---

## 2. Empirical Hardware Benchmarks (Intel Celeron J1900 @ 1.99GHz, 4 Cores, CPU-Only)

| Model | Parameters | Precision | Prompt Eval Speed | Generation Speed | Key Behavioral Findings |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`SmolLM2-135M`** | 135 Million | `Q8_0` | ~44.0 - 46.5 t/s | ~21.4 - 23.2 t/s | Ultra-fast on legacy CPUs; strong grammar/basic code; hallucinates facts without RAG; struggles with double-negation logic (`non-refundable unless...`). |
| **`Qwen2.5-0.5B`** | 494 Million | `Q4_K_M` | ~2.9 t/s | ~2.0 t/s | ~15x slower on SSE4.2 CPU without AVX2; follows structured JSON formatting and logical exceptions accurately out of the box. |

---

## 3. Fine-Tuning vs. RAG Decision Matrix

| Requirement | Recommended Approach | Lesson Proven in Lab |
| :--- | :--- | :--- |
| **New/Changing Private Facts** (Warranties, Prices, SOPs) | **RAG (Retrieval-Augmented Generation)** | Zero retraining needed; eliminates hallucinations immediately when context is injected at runtime. |
| **Strict Output Structure / Tone** (JSON schemas, SQL, jargon) | **LoRA Fine-Tuning** | Trains lightweight adapter weights (`<1.5%` of parameters); requires pushing training `loss < 0.4` to override base model habits. |
| **Production Enterprise Accuracy** | **Hybrid (LoRA + RAG)** | Fine-tune a small model (`1.5B-7B`) to obey strict output rules, then ground every answer in live RAG context. |

---

## 4. Enterprise Scaling Blueprint (From CPU PoC to Multi-GPU Production)

| Layer | Current CPU PoC Setup | Enterprise Production Equivalent |
| :--- | :--- | :--- |
| **Compute Hardware** | Intel Celeron J1900 (SSE4.2 CPU, 0 VRAM) | NVIDIA A100 / H100 / L40S GPUs (24GB-80GB+ VRAM per GPU) |
| **Base Model Size** | `135M` - `500M` (TLM / Tiny) | `7B` - `70B+` (`Qwen2.5-32B`, `Llama-3.3-70B`) |
| **Training Method** | `fp32` LoRA via Hugging Face `SFTTrainer` | `bf16` / `fp8` QLoRA via Distributed Data Parallel (DDP) / DeepSpeed |
| **Quantization Format** | `GGUF` (`Q8_0` / `Q4_K_M`) for CPU RAM | `AWQ`, `GPTQ`, or `FP8` optimized for GPU Tensor Cores |
| **Inference Engine** | `llama-server.exe` (single-node C++ server) | **vLLM** or **TensorRT-LLM** (continuous batching + PagedAttention for 100+ concurrent users) |
| **Retrieval (RAG)** | In-memory keyword overlap (`sns_policies.txt`) | Hybrid Semantic Vector + BM25 Search (**Qdrant**, **pgvector**, or **Elasticsearch**) |
| **API & Security** | Localhost port `8090` | FastAPI Orchestrator behind NGINX/API Gateway with JWT Auth, rate limiting, and audit logs |
