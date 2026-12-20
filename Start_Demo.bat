@echo off
setlocal
cd /d "%~dp0"
where ollama >nul 2>nul
if errorlevel 1 goto noollama
if not exist ".venv\Scripts\python.exe" (
  py -m venv .venv
  if errorlevel 1 goto nopython
)
".venv\Scripts\python.exe" -c "import streamlit" >nul 2>nul
if errorlevel 1 (
  ".venv\Scripts\python.exe" -m pip install streamlit
  if errorlevel 1 goto failed
)
ollama show qwen2.5:1.5b >nul 2>nul
if errorlevel 1 (
  ollama pull qwen2.5:1.5b
  if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -m streamlit run app.py --server.address localhost --browser.gatherUsageStats false
if errorlevel 1 goto failed
exit /b 0
:noollama
echo Install Ollama for Windows from https://ollama.com/download/windows and open it.
goto stop
:nopython
echo Install Python for Windows with the py launcher and try again.
goto stop
:failed
echo Check the error above. Verify that Ollama is open. First setup needs internet.
:stop
pause
exit /b 1
