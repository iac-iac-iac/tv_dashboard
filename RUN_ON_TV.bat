@echo off
title SALES TERMINAL LAUNCHER

:: --- НАСТРОЙКИ ---
:: Укажи ширину твоего основного монитора + 50 пикселей.
:: Если у тебя FullHD (1920x1080), ставь 2000.
:: Если 4K, ставь 4000.
set OFFSET_X=2000
set OFFSET_Y=0

:: Ссылка на дашборд
set URL=http://localhost:5000

:: --- 1. ЗАПУСК СЕРВЕРА ---
echo [1/2] STARTING PYTHON SERVER...
:: Убиваем старые процессы python, чтобы не плодились
taskkill /F /IM python.exe /T >nul 2>&1
:: Запускаем свернутым
start /min python server.py

:: Ждем 2 секунды, пока сервер проснется
timeout /t 2 >nul

:: --- 2. ЗАПУСК БРАУЗЕРА НА ВТОРОМ ЭКРАНЕ ---
echo [2/2] LAUNCHING CHROME ON TV...

:: Объяснение флагов:
:: --kiosk             -> Полный экран, без рамок и крестиков
:: --window-position   -> Главная магия. Сдвигает окно вправо на OFFSET_X
:: --user-data-dir     -> Создает отдельный профиль. Это ВАЖНО. 
::                        Без этого флаг позиции может игнорироваться, если у тебя уже открыт Chrome.

start browser --new-window --kiosk --window-position=%OFFSET_X%,%OFFSET_Y% --user-data-dir="C:\temp\Chrome_TV_Profile" "%URL%"

:: Готово
exit