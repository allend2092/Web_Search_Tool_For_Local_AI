@echo off
REM Web Search Tool Launcher
REM Usage: web_search "your query"

cd /d "%~dp0"

if "%~1"=="" (
    echo Usage: web_search "your search query"
    echo.
    echo For interactive mode: web_search --interactive
    echo For help: web_search --help
    exit /b 1
)

python web_search.py %*
