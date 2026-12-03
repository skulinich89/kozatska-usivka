@echo off
chcp 65001 > nul
cd /d "%~dp0"
echo ===================================================
echo   Шлях Козака: Слобода - Перевірка середовища
echo ===================================================
if not exist venv (
    echo Створення віртуального середовища Python...
    py -m venv venv || python -m venv venv
)
call venv\Scripts\activate.bat
python -c "import importlib.metadata as m; reqs={'ursina':(6,1),'pillow':(10,0),'numpy':(1,24)}; bad=[k for k,v in reqs.items() if tuple(int(x) for x in m.version(k).split('.')[:2] if x.isdigit()) < v]; exit(1 if bad else 0)" 2>nul
if %errorlevel% equ 0 (
    echo Усі пакети вже встановлені та актуальні - ОК!
) else (
    echo Встановлення або оновлення відсутніх/застарілих пакетів...
    python -m pip install -r requirements.txt
)
echo Запуск гри...
python main.py
pause
