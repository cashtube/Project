@echo off
echo ============================================
echo CSPRO - Installation Script
echo ============================================
echo.

echo [1/3] Creating directories...
if not exist "uploads" mkdir uploads
if not exist "pcap_files" mkdir pcap_files
if not exist "templates" mkdir templates
if not exist "static\css" mkdir static\css
if not exist "static\js" mkdir static\js
echo Done!
echo.

echo [2/3] Installing Python dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt
echo Done!
echo.

echo [3/3] Checking Wireshark/TShark installation...
where tshark >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo TShark found!
) else (
    echo WARNING: TShark not found!
    echo Please install Wireshark from: https://www.wireshark.org/download.html
    echo Make sure to install with TShark and add to PATH
)
echo.

echo ============================================
echo Installation Complete!
echo ============================================
echo.
echo To run CSPRO:
echo   1. Open Command Prompt as Administrator
echo   2. Navigate to this directory
echo   3. Run: python app.py
echo   4. Open browser: http://localhost:5000
echo.
echo Default Credentials:
echo   Admin - Username: admin, Password: admin123
echo   User  - Username: user,  Password: user123
echo.
pause
