@echo off
echo 🧪 Running DeepSeek HRM System Tests
echo ====================================

call venv\Scripts\activate
python tests\test_system.py

echo.
echo Tests completed. Press any key to continue...
pause >nul