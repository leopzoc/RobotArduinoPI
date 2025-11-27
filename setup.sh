#!/bin/bash

# RobotArduinoPI Setup Script
# This script automates the installation of dependencies for the RobotArduinoPI project.
# It is designed for Ubuntu/Debian-based systems (tested on Ubuntu 22.04/Xubuntu).

set -e  # Exit immediately if a command exits with a non-zero status.

echo "=== RobotArduinoPI Setup ==="
echo "This script will install system dependencies and set up Python virtual environments."
echo "Please ensure you have sudo privileges."
echo ""

# 1. System Dependencies
echo "[1/4] Installing system dependencies (apt)..."
sudo apt update
sudo apt install -y python3-venv python3-dev portaudio19-dev mpv espeak-ng ffmpeg git build-essential

# Check for Python 3.11 (required for Chatterbox)
if ! command -v python3.11 &> /dev/null; then
    echo "Python 3.11 not found. Installing..."
    sudo apt install -y python3.11 python3.11-venv python3.11-dev
else
    echo "Python 3.11 is already installed."
fi

echo ""

# 2. Main Virtual Environment (Python 3.10/Default)
echo "[2/4] Setting up main virtual environment (venv)..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Created 'venv'."
else
    echo "'venv' already exists."
fi

echo "Installing main dependencies..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
deactivate
echo "Main dependencies installed."
echo ""

# 3. Chatterbox Virtual Environment (Python 3.11)
echo "[3/4] Setting up Chatterbox virtual environment (venv_chatterbox)..."
if [ ! -d "venv_chatterbox" ]; then
    python3.11 -m venv venv_chatterbox
    echo "Created 'venv_chatterbox'."
else
    echo "'venv_chatterbox' already exists."
fi

echo "Installing Chatterbox dependencies..."
source venv_chatterbox/bin/activate
pip install --upgrade pip
pip install chatterbox-tts fastapi uvicorn requests
deactivate
echo "Chatterbox dependencies installed."
echo ""

# 4. Permissions
echo "[4/4] Setting permissions..."
chmod +x main.py
chmod +x setup.sh

echo ""
echo "=== Setup Complete! ==="
echo "To start the robot:"
echo "  source venv/bin/activate"
echo "  python main.py"
echo ""
echo "Note: If you use Chatterbox TTS, the system will automatically use the 'venv_chatterbox' environment."
