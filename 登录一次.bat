@echo off
chcp 65001 >nul
title 校园助手 · 登录（学习通 + 到梦空间）
cd /d "%~dp0"
python run.py login
echo.
pause
