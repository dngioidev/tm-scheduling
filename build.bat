@echo off
echo Cleaning previous builds...
rmdir /s /q build dist

echo Installing requirements (if any)...
pip install customtkinter pandas openpyxl

echo Building executable...
pyinstaller --clean main.spec

echo Build complete! The application is located in the "dist" folder.
pause
