@echo off
rem Creates or updates the translation files (.ts) with the Python of QGIS (adapt QGIS_ROOT if needed),
rem see update_translations.py.
if "%QGIS_ROOT%"=="" set QGIS_ROOT=C:\Program Files\QGIS 3.40.7
cd /d "%~dp0"
call "%QGIS_ROOT%\bin\python-qgis-ltr.bat" -W ignore update_translations.py
