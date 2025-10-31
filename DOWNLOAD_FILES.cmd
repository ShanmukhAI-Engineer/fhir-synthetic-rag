@echo off
REM ================================================================================
REM Download POC Files from GitHub - Windows CMD Script
REM ================================================================================

echo.
echo ================================================================================
echo  Downloading FHIR POC Files from GitHub
echo ================================================================================
echo.

set BASE_URL=https://raw.githubusercontent.com/ShanmukhAI-Engineer/fhir-synthetic-rag/feature/custom-llm-enterprise-xyz

REM Create directory structure
echo [1/4] Creating directory structure...
mkdir fhir-poc 2>nul
cd fhir-poc
mkdir src 2>nul
mkdir data 2>nul
mkdir data\knowledge_base 2>nul

REM Download source files
echo [2/4] Downloading source files...

curl -L -o src\poc_config.py "%BASE_URL%/src/poc_config.py"
if errorlevel 1 (echo ERROR: Failed to download poc_config.py & pause & exit /b 1)

curl -L -o src\poc_loader.py "%BASE_URL%/src/poc_loader.py"
if errorlevel 1 (echo ERROR: Failed to download poc_loader.py & pause & exit /b 1)

curl -L -o src\poc_vector_store.py "%BASE_URL%/src/poc_vector_store.py"
if errorlevel 1 (echo ERROR: Failed to download poc_vector_store.py & pause & exit /b 1)

curl -L -o src\poc_generator.py "%BASE_URL%/src/poc_generator.py"
if errorlevel 1 (echo ERROR: Failed to download poc_generator.py & pause & exit /b 1)

curl -L -o src\poc_cli.py "%BASE_URL%/src/poc_cli.py"
if errorlevel 1 (echo ERROR: Failed to download poc_cli.py & pause & exit /b 1)

REM Create empty __init__.py
echo. > src\__init__.py

REM Download configuration files
echo [3/4] Downloading configuration files...

curl -L -o requirements.txt "%BASE_URL%/requirements.txt"
if errorlevel 1 (echo ERROR: Failed to download requirements.txt & pause & exit /b 1)

curl -L -o .env.enterprise.example "%BASE_URL%/.env.enterprise.example"
if errorlevel 1 (echo ERROR: Failed to download .env.enterprise.example & pause & exit /b 1)

curl -L -o README_ENTERPRISE.md "%BASE_URL%/README_ENTERPRISE.md"
if errorlevel 1 (echo ERROR: Failed to download README_ENTERPRISE.md & pause & exit /b 1)

REM Summary
echo [4/4] Download complete!
echo.
echo ================================================================================
echo  Files downloaded successfully!
echo ================================================================================
echo.
echo Downloaded:
echo   - 5 Python source files (src/)
echo   - requirements.txt
echo   - .env.enterprise.example
echo   - README_ENTERPRISE.md
echo.
echo Next steps:
echo   1. Copy .env.enterprise.example to .env
echo   2. Edit .env with your LLM credentials
echo   3. Run: conda create -n fhir-poc python=3.10 -y
echo   4. Run: conda activate fhir-poc
echo   5. Run: pip install -r requirements.txt
echo   6. Test: python -m src.poc_cli stats
echo.
echo See README_ENTERPRISE.md for complete instructions.
echo.
pause
