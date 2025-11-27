import shutil
import sys
import os

print(f"Python executable: {sys.executable}")
print(f"PATH: {os.environ.get('PATH')}")

mpv_path = shutil.which("mpv")
print(f"mpv path: {mpv_path}")

try:
    import pyaudio
    print("pyaudio imported successfully")
except Exception as e:
    print(f"pyaudio import failed: {e}")

try:
    import sounddevice
    print("sounddevice imported successfully")
except ImportError:
    print("sounddevice not installed")
except Exception as e:
    print(f"sounddevice import failed: {e}")
