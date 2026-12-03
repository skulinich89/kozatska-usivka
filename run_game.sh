#!/usr/bin/env bash
set -e
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate
if python3 -c "import importlib.metadata as m; reqs={'ursina':(6,1),'pillow':(10,0),'numpy':(1,24)}; bad=[k for k,v in reqs.items() if tuple(int(x) for x in m.version(k).split('.')[:2] if x.isdigit()) < v]; exit(1 if bad else 0)" 2>/dev/null; then
    echo "Усі пакети вже встановлені та актуальні - ОК!"
else
    echo "Встановлення або оновлення пакетів..."
    pip install -r requirements.txt
fi
python3 main.py
