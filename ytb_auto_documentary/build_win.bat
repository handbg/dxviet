@echo off
cd /d %~dp0
py -3 -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt pyinstaller
pyinstaller --clean YTB_Auto_Documentary_Studio.spec
echo Build done. Output: dist\
