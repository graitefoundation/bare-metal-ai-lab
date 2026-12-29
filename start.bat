@echo off
title Bare-Metal Local AI Lab Launcher
cd /d C:\bare-metal-ai

:menu
cls
echo ========================================================
echo        BARE-METAL LOCAL AI LAB - QUICK LAUNCHER
echo ========================================================
echo   1. Run llama-cli (Interactive Chat: SmolLM2-135M Base)
echo   2. Run llama-cli (Interactive Chat: Custom SNS-KB-135M)
echo   3. Run llama-cli (Interactive Chat: Qwen2.5-0.5B)
echo   4. Start llama-server API (Port 8090 - Custom 135M)
echo   5. Start llama-server API (Port 8090 - Qwen2.5-0.5B)
echo   6. Start FastAPI RAG Service (Port 8095 - Swagger UI)
echo   7. Launch FULL STACK (Server 8090 + FastAPI 8095)
echo   0. Exit
echo ========================================================
set /p choice=Enter option number [0-7]: 

if "%choice%"=="1" goto cli_135
if "%choice%"=="2" goto cli_sns
if "%choice%"=="3" goto cli_qwen
if "%choice%"=="4" goto srv_sns
if "%choice%"=="5" goto srv_qwen
if "%choice%"=="6" goto fastapi
if "%choice%"=="7" goto fullstack
if "%choice%"=="0" exit
goto menu

:cli_135
cls
echo Starting SmolLM2-135M (Type /exit to return)...
llama-cli.exe -m smollm2-135m.gguf --chat-template chatml --temp 0.0 --seed 42
pause
goto menu

:cli_sns
cls
echo Starting Custom Trained SNS-KB-135M (Type /exit to return)...
llama-cli.exe -m sns-kb-135m.gguf --chat-template chatml -sys "You are the official internal assistant for SNS Exports." --temp 0.0 --seed 42
pause
goto menu

:cli_qwen
cls
echo Starting Qwen2.5-0.5B (Type /exit to return)...
llama-cli.exe -m qwen2.5-0.5b.gguf --chat-template chatml --temp 0.0 --seed 42
pause
goto menu

:srv_sns
cls
echo Starting llama-server on http://localhost:8090 with sns-kb-135m.gguf...
llama-server.exe -m sns-kb-135m.gguf --port 8090
pause
goto menu

:srv_qwen
cls
echo Starting llama-server on http://localhost:8090 with qwen2.5-0.5b.gguf...
llama-server.exe -m qwen2.5-0.5b.gguf --port 8090
pause
goto menu

:fastapi
cls
echo Starting FastAPI RAG Microservice on http://127.0.0...
call .\venv\Scripts\activate.bat
uvicorn rag_api:app --host 127.0.0.1 --port 8095
pause
goto menu

:fullstack
cls
echo Launching llama-server (8090) and FastAPI RAG (8095) in separate windows...
start "LLM Engine (Port 8090)" cmd /k "cd /d C:\bare-metal-ai && llama-server.exe -m qwen2.5-0.5b.gguf --port 8090"
timeout /t 4 >nul
start "FastAPI RAG (Port 8095)" cmd /k "cd /d C:\bare-metal-ai && call .\venv\Scripts\activate.bat && uvicorn rag_api:app --host 127.0.0.1 --port 8095"
start http://127.0.0
goto menu
