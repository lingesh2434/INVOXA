@echo off
cd /d "D:\Lingesh\VS Code\Projects\smart_shop_billing"

start "Mohan Coolbar App" /min cmd /k "python -m streamlit run app.py --server.port 8501 --server.headless true"

timeout /t 5 /nobreak >nul
start "" brave.exe http://localhost:8501