import sys
import os
import time
from robot_arduino.model.enums import VoiceMood
from robot_arduino.services.tts_strategy.chatterbox_service import ChatterBoxTTSService

def test_chatterbox():
    print("Initializing ChatterBoxTTSService...")
    # This should trigger the server start
    service = ChatterBoxTTSService(language="it", device="cpu") # Use CPU for testing to be safe
    
    print("Waiting for server to be ready...")
    time.sleep(5)
    
    print("Speaking...")
    service.speak("Ciao, questo è un test di integrazione.", VoiceMood.HAPPY)
    
    print("Done.")

if __name__ == "__main__":
    test_chatterbox()
