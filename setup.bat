@echo off
echo 🛠️ DeepSeek HRM System Setup
echo =============================

echo 📦 Installing Ollama...
winget install Ollama.Ollama

echo ⏳ Waiting for Ollama to initialize...
timeout /t 5 /nobreak >nul

echo 🤖 Downloading DeepSeek models...
echo This will download ~6GB total, please be patient...

ollama pull deepseek-r1:8b
if %errorlevel% neq 0 (
    echo ❌ Failed to download deepseek-r1:8b
    pause
    exit /b 1
)

ollama pull deepseek-r1:1.5b
if %errorlevel% neq 0 (
    echo ❌ Failed to download deepseek-r1:1.5b
    pause
    exit /b 1
)

echo 🐍 Setting up Python environment...
python -m venv venv
call venv\Scripts\activate

echo 📚 Installing Python packages...
pip install requests pandas numpy matplotlib ollama fastapi uvicorn gradio

echo ✅ Setup complete!
echo To start the system, run the Python files directly
pause