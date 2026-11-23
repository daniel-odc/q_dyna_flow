@echo off
rem Runs the Q Dyna Flow test suite with the Python of QGIS and its GDAL environment (adapt QGIS_ROOT if needed).
if "%QGIS_ROOT%"=="" set QGIS_ROOT=C:\Program Files\QGIS 3.40.7
cd /d "%~dp0.."
call "%QGIS_ROOT%\bin\python-qgis-ltr.bat" -W ignore -m unittest discover -s q_dyna_flow/tests -t . %*
call "%QGIS_ROOT%\bin\python-qgis-ltr.bat" -W ignore -m unittest q_dyna_flow.modules.stop_and_go.test_stop_and_go %*
