import sys
import os
import time
from robot_arduino.model.enums import VoiceMood
from robot_arduino.services.tts_strategy.coqui_xtts_service import CoquiXTTSService

# Mock RobotClient to verify commands
class MockRobotClient:
    def send_command(self, cmd: str):
        print(f"[MOCK CLIENT] Sending command: {cmd}")

# Mock Commands
def mock_set_talk_mode(client):
    print(f"[MOCK COMMAND] LED TALK MODE ACTIVATED at {time.time()}")

# Monkey patch the command for testing
import robot_arduino.commands.mode_commands
robot_arduino.commands.mode_commands.SetTalkModeCommand = lambda client: type('obj', (object,), {'execute': lambda: mock_set_talk_mode(client)})

def test_sync():
    print("--- Test Sync Audio/LED ---")
    
    # Initialize Service
    tts = CoquiXTTSService(
        language="it-IT",
        device="cpu" # or cuda
    )
    
    print(f"Start generation at {time.time()}")
    
    def on_start():
        print(f"CALLBACK TRIGGERED at {time.time()}")
        print("LEDs should start flashing NOW.")

    # Speak
    tts.speak("Ciao, questa è una prova di sincronizzazione.", VoiceMood.NEUTRAL, on_start_audio=on_start)
    
    print(f"End speak at {time.time()}")

if __name__ == "__main__":
    test_sync()
