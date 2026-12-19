@echo off
start "" python "%~dp0live_feed_server.py"
timeout /t 2 /nobreak >nul
start "" "%~dp0Personal_Chart_Board-v3.html"
