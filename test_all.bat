@echo off
echo ===================================================
echo Running AI Travel Agent Test Suite
echo ===================================================
cd backend
set PYTHONPATH=.
pytest -v
pause
