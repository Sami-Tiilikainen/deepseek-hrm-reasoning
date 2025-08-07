@echo off
echo 🌐 Starting DeepSeek HRM Web Interface
echo =====================================

echo 📋 Checking Ollama service...
ollama serve >nul 2>&1 &
timeout /t 2 /nobreak >nul

echo 🧠 Verifying models...
ollama list | findstr deepseek-r1 >nul
if %errorlevel% neq 0 (
    echo ❌ DeepSeek models not found!
    echo Please run: ollama pull deepseek-r1:8b && ollama pull deepseek-r1:1.5b
    pause
    exit /b 1
)

echo ✅ Models verified!

echo 🌐 Starting web interface at http://localhost:7860
call venv\Scripts\activate
python src\web_interface.py

pause