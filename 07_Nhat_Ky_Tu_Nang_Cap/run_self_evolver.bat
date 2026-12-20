@echo off
chcp 65001 >nul
cd /d C:\DRHAODUONG_SUPREME\DRHAODUONG_EMPIRE_V1000
"C:\Program Files\Python312\python.exe" "C:\DRHAODUONG_SUPREME\DRHAODUONG_EMPIRE_V1000\07_Nhat_Ky_Tu_Nang_Cap\self_evolver.py"
if "%1"=="--pause" pause
