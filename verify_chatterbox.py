import torch
import sys

print(f"Python version: {sys.version}")
print(f"Torch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")

if torch.cuda.is_available():
    print(f"CUDA device: {torch.cuda.get_device_name(0)}")
else:
    print("WARNING: CUDA not available. ChatterBox will be slow.")

try:
    print("Importing Chatterbox...")
    from chatterbox import ChatterboxTTS
    print("Chatterbox imported successfully.")
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Initializing Chatterbox on {device}...")
    tts = ChatterboxTTS(device=device)
    print("Chatterbox initialized.")
    
except Exception as e:
    print(f"Chatterbox error: {e}")
    import traceback
    traceback.print_exc()
