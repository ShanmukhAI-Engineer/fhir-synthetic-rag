@echo off
REM ================================================================================
REM Push Script for Enterprise LLM Feature
REM ================================================================================

echo.
echo ================================================================================
echo  Pushing Enterprise LLM Feature to GitHub
echo ================================================================================
echo.

cd /d E:\shanmukh\AgenticAI\fhir-synthetic-rag

echo [1/5] Checking current directory...
cd
if not exist .git (
    echo ERROR: Not in a git repository!
    echo Please navigate to: E:\shanmukh\AgenticAI\fhir-synthetic-rag
    pause
    exit /b 1
)

echo [2/5] Fetching latest changes...
git fetch --all

echo [3/5] Checking out feature branch...
git checkout feature/custom-llm-enterprise-xyz
if errorlevel 1 (
    echo.
    echo Branch doesn't exist locally. Creating from remote...
    git checkout -b feature/custom-llm-enterprise-xyz origin/feature/custom-llm-enterprise-xyz
    if errorlevel 1 (
        echo.
        echo ERROR: Could not find remote branch.
        echo This means the remote workspace changes haven't been synced yet.
        echo.
        echo SOLUTION: Use the bundle file method (see BUNDLE_PUSH.cmd)
        pause
        exit /b 1
    )
)

echo [4/5] Verifying branch status...
git status

echo [5/5] Pushing to GitHub...
echo.
echo You will be prompted for credentials:
echo   Username: ShanmukhAI-Engineer
echo   Password: [Your GitHub Personal Access Token]
echo.
echo Get token at: https://github.com/settings/tokens
echo.

git push -u origin feature/custom-llm-enterprise-xyz

if errorlevel 1 (
    echo.
    echo ================================================================================
    echo  Push failed! Common issues:
    echo ================================================================================
    echo.
    echo 1. Authentication failed
    echo    - Generate token at: https://github.com/settings/tokens
    echo    - Scopes needed: repo
    echo.
    echo 2. Branch already exists and has conflicts
    echo    - Run: git pull origin feature/custom-llm-enterprise-xyz
    echo    - Then: git push origin feature/custom-llm-enterprise-xyz
    echo.
    echo 3. Permission denied
    echo    - Verify you have write access to the repository
    echo.
    pause
    exit /b 1
)

echo.
echo ================================================================================
echo  SUCCESS! Branch pushed to GitHub
echo ================================================================================
echo.
echo Next steps:
echo 1. Create Pull Request at:
echo    https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag/compare/feature/custom-llm-enterprise-xyz
echo.
echo 2. Review README_ENTERPRISE.md for setup instructions
echo.
echo 3. Create .env file with your xyz API credentials
echo.
pause
