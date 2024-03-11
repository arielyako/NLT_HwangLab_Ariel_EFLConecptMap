@echo off
wt -p "Command Prompt" -d . -commandLine "pushd %~dp0 & CALL .venv\Scripts\activate.bat & cmd /k"
