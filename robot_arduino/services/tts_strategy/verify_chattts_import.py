import sys
import os

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

try:
    import ChatTTS
    import soundfile
    import torch
    import numpy
    print("Imports successful.")
except ImportError as e:
    print(f"Import failed: {e}")
    sys.exit(1)

print("ChatTTS version:", ChatTTS.__file__)
