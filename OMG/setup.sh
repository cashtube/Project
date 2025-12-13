#!/bin/bash

echo "============================================"
echo "CSPRO - Installation Script"
echo "============================================"
echo ""

echo "[1/3] Creating directories..."
mkdir -p uploads pcap_files templates static/css static/js
echo "Done!"
echo ""

echo "[2/3] Installing Python dependencies..."
python3 -m pip install --upgrade pip
pip3 install -r requirements.txt
echo "Done!"
echo ""

echo "[3/3] Checking TShark installation..."
if command -v tshark &> /dev/null; then
    echo "TShark found!"
else
    echo "WARNING: TShark not found!"
    echo "Please install:"
    echo "  Ubuntu/Debian: sudo apt-get install tshark"
    echo "  macOS: brew install wireshark"
fi
echo ""

echo "============================================"
echo "Installation Complete!"
echo "============================================"
echo ""
echo "To run CSPRO:"
echo "  1. Run with sudo: sudo python3 app.py"
echo "  2. Open browser: http://localhost:5000"
echo ""
echo "Default Credentials:"
echo "  Admin - Username: admin, Password: admin123"
echo "  User  - Username: user,  Password: user123"
echo ""
