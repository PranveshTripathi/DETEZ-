@echo off
:: Navigate to project root directory
cd /d "D:\python\projects\DETEZ"

:: Activate virtual environment
call .venv\Scripts\activate

:: Execute the conversion script
python intermediate\service\converter.py