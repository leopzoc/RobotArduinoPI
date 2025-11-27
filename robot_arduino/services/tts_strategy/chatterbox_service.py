import os
import sys
import tempfile
import subprocess
import requests
import time
from typing import Optional, Callable

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from robot_arduino.services.tts_strategy.tts_service import TTSService
from robot_arduino.model.enums import VoiceMood

try:
    from chatterbox import ChatterboxTTS
except ImportError:
    print("[ChatterBoxTTSService] Missing 'chatterbox-tts'. Install it via pip.")
    ChatterboxTTS = None

class ChatterBoxTTSService(TTSService):
    """
    TTS Service using ChatterBox via a local microservice (Python 3.11).
    """
    SERVER_URL = "http://127.0.0.1:8002"
    SERVER_SCRIPT = "chatterbox_server.py"
    VENV_PYTHON = "venv_chatterbox/bin/python"

    def __init__(
        self,
        language: str = "it",
        device: str = "cuda" 
    ) -> None:
        self.language = language
        self.device = device
        self.server_process = None
        
        # Check if server is running, if not start it
        if not self._is_server_running():
            self._start_server()
        else:
            print("[ChatterBoxTTSService] Server appears to be running.")

    def _is_server_running(self) -> bool:
        try:
            response = requests.get(f"{self.SERVER_URL}/health", timeout=1)
            return response.status_code == 200
        except requests.RequestException:
            return False

    def _start_server(self):
        print("[ChatterBoxTTSService] Starting Chatterbox server...")
        cwd = os.getcwd()
        python_path = os.path.join(cwd, self.VENV_PYTHON)
        script_path = os.path.join(cwd, self.SERVER_SCRIPT)
        
        if not os.path.exists(python_path):
            print(f"[ChatterBoxTTSService] Error: Python interpreter not found at {python_path}")
            return

        if not os.path.exists(script_path):
            print(f"[ChatterBoxTTSService] Error: Server script not found at {script_path}")
            return

        # Start in background
        self.server_process = subprocess.Popen(
            [python_path, script_path],
            stdout=sys.stdout, # Redirect to main stdout for debugging
            stderr=sys.stderr,
            cwd=cwd
        )
        
        # Wait a bit for startup
        print("[ChatterBoxTTSService] Waiting for server to start...")
        for _ in range(120): # Wait up to 60 seconds
            time.sleep(0.5)
            if self._is_server_running():
                print("[ChatterBoxTTSService] Server started successfully.")
                return
        
        print("[ChatterBoxTTSService] Warning: Server did not respond in time.")

    def speak(self, text: str, mood: VoiceMood, on_start_audio: Optional[Callable[[], None]] = None) -> None:
        if not text or not text.strip(): return

        print(f"[ChatterBoxTTSService] Requesting ({mood.name}): '{text}'")

        # Retry logic
        max_retries = 2
        for attempt in range(max_retries):
            try:
                payload = {
                    "text": text,
                    "language": self.language,
                    "mood": mood.name.lower()
                }
                
                # Increase timeout to 60s for slow generation
                response = requests.post(f"{self.SERVER_URL}/synthesize", json=payload, timeout=60)
                response.raise_for_status()
                
                data = response.json()
                audio_path = data.get("audio_path")
                
                if not audio_path or not os.path.exists(audio_path):
                    print(f"[ChatterBoxTTSService] Error: Invalid audio path returned: {audio_path}")
                    return

                # Play audio
                if on_start_audio:
                    on_start_audio()
                
                self._play_with_mpv(audio_path)
                return # Success

            except Exception as e:
                print(f"[ChatterBoxTTSService] Generation error (Attempt {attempt+1}/{max_retries}): {e}")
                # Try to restart server if connection failed
                if isinstance(e, requests.RequestException):
                    print("[ChatterBoxTTSService] Connection failed. Attempting to restart server...")
                    self._start_server()
                
                if attempt == max_retries - 1:
                    print("[ChatterBoxTTSService] Failed after retries.")

    def _play_with_mpv(self, file_path: str):
        try:
            subprocess.run(
                ["mpv", "--no-terminal", file_path],
                check=True
            )
        except Exception as e:
            print(f"[ChatterBoxTTSService] Error playing audio: {e}")

    def cleanup(self):
        """
        Explicitly terminate the server process.
        """
        if self.server_process:
            print("[ChatterBoxTTSService] Terminating server process...")
            self.server_process.terminate()
            try:
                self.server_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                print("[ChatterBoxTTSService] Server process did not terminate gracefully, killing it...")
                self.server_process.kill()
            self.server_process = None

    def __del__(self):
        # Cleanup process on exit
        self.cleanup()

