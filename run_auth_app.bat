@echo off
echo Starting ePurse Assistant with Customer Authentication...
echo.

REM Try different ways to run Streamlit
python -m streamlit run app_with_auth.py
if %errorlevel% neq 0 (
    echo Streamlit module not found, trying direct Python execution...
    python app_with_auth.py
)

pause