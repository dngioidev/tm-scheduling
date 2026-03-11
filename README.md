# Toastmasters Schedule App

A standalone desktop application for managing Toastmasters schedules, built with Python and `customtkinter`.

## How to Build the Executable (.exe)

**Prerequisites:** You need Python installed on your system.

1. Double-click the `build.bat` file.
2. The script will automatically clean previous builds, ensure required libraries are installed, and compile the application.
3. Once the black command prompt window says "Build complete!", a new folder named `dist` will be created.
4. Open the `dist` folder. You will find the generated executable file (`main.exe`) inside, which you can run directly or send to other users.

### Manual Build Instructions
If you prefer to build the app manually via the command line, run:
```bash
pip install pyinstaller customtkinter pandas openpyxl
pyinstaller --clean main.spec
```
