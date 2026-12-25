@echo off
setlocal
cd /d "%~dp0"
set "PIP_NO_CACHE_DIR=1"
set "VENV=.build-venv-312"
set "PY=%VENV%\Scripts\python.exe"

if not exist "%PY%" (
  py -3.12 -m venv "%VENV%" || exit /b 1
)
"%PY%" -m pip install --no-cache-dir -r requirements.txt || exit /b 1
"%PY%" -m pip install --no-cache-dir -r requirements-build.txt || exit /b 1
"%PY%" build_support.py --check || exit /b 1
"%PY%" -m unittest discover -s tests -v || exit /b 1
"%PY%" -m PyInstaller --noconfirm --clean "SSTool+.spec" || exit /b 1
echo Built dist\SSTool+.exe
