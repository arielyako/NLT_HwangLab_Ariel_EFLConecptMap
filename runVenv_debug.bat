pushd %~dp0
CALL .venv\Scripts\activate.bat
CALL Flask run --debug --port 4999
cmd /k
