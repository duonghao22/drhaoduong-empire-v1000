@echo off
chcp 65001 >nul
title MO 5 CONG CHROME DOC LAP (9222-9226) - DRHAODUONG V1000
set "CHROME=C:\Program Files\Google\Chrome\Application\chrome.exe"
if not exist "%CHROME%" set "CHROME=C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
if not exist "%CHROME%" (
  echo [LOI] Khong tim thay Google Chrome.
  pause
  exit /b 1
)

set "BASE=C:\DRHAODUONG_SUPREME\DRHAODUONG_EMPIRE_V1000\chrome_profiles"
for %%P in (9222 9223 9224 9225 9226) do (
  if not exist "%BASE%\port_%%P" mkdir "%BASE%\port_%%P"
)

start "" "%CHROME%" --remote-debugging-port=9222 --user-data-dir="%BASE%\port_9222" --no-first-run --no-default-browser-check
start "" "%CHROME%" --remote-debugging-port=9223 --user-data-dir="%BASE%\port_9223" --no-first-run --no-default-browser-check
start "" "%CHROME%" --remote-debugging-port=9224 --user-data-dir="%BASE%\port_9224" --no-first-run --no-default-browser-check
start "" "%CHROME%" --remote-debugging-port=9225 --user-data-dir="%BASE%\port_9225" --no-first-run --no-default-browser-check
start "" "%CHROME%" --remote-debugging-port=9226 --user-data-dir="%BASE%\port_9226" --no-first-run --no-default-browser-check

echo [OK] Da mo 5 cong Chrome cach ly: 9222 (Facebook), 9223 (YouTube), 9224 (TikTok), 9225 (Gumroad/KDP), 9226 (GitHub Pages).
exit /b 0
