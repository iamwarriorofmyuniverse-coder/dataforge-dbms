@echo off
title DataForge DBMS Studio
python main.py
if %ERRORLEVEL% NEQ 0 (
    pause
)
