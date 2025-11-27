import sys
import os

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

try:
    from robot_arduino.services.stt_strategy.whisper_recognizer_service import WhisperRecognizerService
    print("Import successful.")
    
    # Initialize to trigger model load (might download)
    print("Attempting to load model (tiny)...")
    service = WhisperRecognizerService(model_size="tiny", device="cpu")
    print("Model loaded successfully.")
    
except Exception as e:
    print(f"Verification failed: {e}")
    import traceback
    traceback.print_exc()
