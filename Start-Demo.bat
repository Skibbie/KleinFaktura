@echo off
rem Startet KleinFaktura aus dem Quellcode mit Beispieldaten im Ordner demo-daten (nie mit echten Daten).
rem Beim ersten Start werden die Beispieldaten angelegt. Neu anlegen: python tools\make_demo_data.py
cd /d "%~dp0"
if not exist "demo-daten\KLEINFAKTURA-DEMO" python tools\make_demo_data.py
set "FAKTURA_DATA_DIR=%~dp0demo-daten"
start "" pythonw main.py
