# SimpleAnalysis

Восстановленная версия по заданию и фрагментам отчёта. Python 3.12.
В PyCharm откройте папку с main.py и выберите интерпретатор Python 3.12.
В терминале из этой папки выполните:

    python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe main.py
    .venv\Scripts\python.exe -m unittest -v

В Linux и macOS замените .venv\Scripts\python.exe на .venv/bin/python.
При первом запуске нужны интернет для установки и право записи в папку проекта.
Все файлы results перезаписываются при запуске. Числа задаются генератором с seed=42.
Столбцы data.csv содержат независимые порядки. frequency.csv содержит частоты
для непустых интервалов. На графике пустые интервалы остаются пробелами.
Проверки записаны в test_main.py. Протокол контрольного запуска — tests.txt.
