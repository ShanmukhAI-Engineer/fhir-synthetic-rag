@echo off
REM ================================================================================
REM Bundle Push Method - For when remote workspace and local are disconnected
REM ================================================================================

echo.
echo ================================================================================
echo  Enterprise LLM Feature - Bundle Push Method
echo ================================================================================
echo.
echo This method is for when your local repo and remote workspace are separate.
echo.

cd /d E:\shanmukh\AgenticAI\fhir-synthetic-rag

echo [1/4] Checking current directory...
cd
if not exist .git (
    echo ERROR: Not in a git repository!
    echo Please navigate to: E:\shanmukh\AgenticAI\fhir-synthetic-rag
    pause
    exit /b 1
)

echo.
echo [2/4] Instructions to get the bundle file:
echo.
echo The remote workspace created a bundle file at:
echo   /tmp/enterprise-llm-feature.bundle
echo.
echo You need to download this file and place it in:
echo   E:\shanmukh\AgenticAI\fhir-synthetic-rag\
echo.
echo Once downloaded, press any key to continue...
pause > nul

if not exist enterprise-llm-feature.bundle (
    echo.
    echo ERROR: Bundle file not found!
    echo Expected: E:\shanmukh\AgenticAI\fhir-synthetic-rag\enterprise-llm-feature.bundle
    echo.
    echo Please download the bundle file from the remote workspace first.
    pause
    exit /b 1
)

echo.
echo [3/4] Applying bundle to local repository...
git fetch enterprise-llm-feature.bundle feature/custom-llm-enterprise-xyz:feature/custom-llm-enterprise-xyz

if errorlevel 1 (
    echo ERROR: Failed to fetch from bundle!
    pause
    exit /b 1
)

echo.
echo [4/4] Pushing to GitHub...
git checkout feature/custom-llm-enterprise-xyz
git push -u origin feature/custom-llm-enterprise-xyz

if errorlevel 1 (
    echo.
    echo ================================================================================
    echo  Push failed! You may need to authenticate.
    echo ================================================================================
    echo.
    echo Generate a Personal Access Token at:
    echo https://github.com/settings/tokens
    echo.
    echo When prompted:
    echo   Username: ShanmukhAI-Engineer
    echo   Password: [paste your token]
    echo.
    pause
    exit /b 1
)

echo.
echo ================================================================================
echo  SUCCESS! Branch pushed to GitHub
echo ================================================================================
echo.
echo Verify at: https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag/tree/feature/custom-llm-enterprise-xyz
echo.
echo Create PR at: https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag/compare/feature/custom-llm-enterprise-xyz
echo.
pause
