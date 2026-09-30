@echo off
rem Runs the Q Dyna Flow test suite with the Python of QGIS (adapt QGIS_ROOT if needed).
if "%QGIS_ROOT%"=="" set QGIS_ROOT=C:\Program Files\QGIS 3.40.7
cd /d "%~dp0.."
"%QGIS_ROOT%\apps\Python312\python.exe" -W ignore -m unittest discover -s q_dyna_flow/tests -t . %*
