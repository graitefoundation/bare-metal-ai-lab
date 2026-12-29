# Quick Restart Guide (After PC Reboot)

## Option A: One-Click Menu Launcher (`start.bat`)
Double-click **`C:\bare-metal-ai\start.bat`** from Windows Explorer (or run `.\start.bat` in PowerShell):
* **Options 1-3:** Opens `llama-cli.exe` directly in your terminal for offline chat with `smollm2-135m.gguf`, `sns-kb-135m.gguf`, or `qwen2.5-0.5b.gguf`.
* **Options 4-5:** Starts `llama-server.exe` on `http://localhost:8090` (Web UI + OpenAI-compatible API).
* **Option 6:** Activates `venv` and starts your FastAPI RAG service on `http://127.0.0`.
* **Option 7 (Full Stack):** Opens both servers in separate windows automatically and launches Swagger UI in your browser.

## Option B: Manual PowerShell Commands
1. **Terminal 1 (LLM Engine):**
   `cd C:\bare-metal-ai; llama-server.exe -m qwen2.5-0.5b.gguf --port 8090`
2. **Terminal 2 (FastAPI RAG & Order Extractor):**
   `cd C:\bare-metal-ai; .\venv\Scripts\Activate.ps1; uvicorn rag_api:app --host 127.0.0.1 --port 8095`
