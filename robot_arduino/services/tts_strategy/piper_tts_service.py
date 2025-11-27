import os
import sys
import wave
import tempfile
import threading
import queue
import subprocess
from pathlib import Path
from typing import Optional, Callable

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from robot_arduino.services.tts_strategy.tts_service import TTSService
from robot_arduino.model.enums import VoiceMood

try:
    from piper import PiperVoice
except ImportError:
    print("[PiperTTSService] Missing 'piper-tts'. Install it via pip.")
    PiperVoice = None

class PiperTTSService(TTSService):
    """
    TTS Service using Piper (fast, local, neural).
    """

    def __init__(
        self,
        model_path: str = "robot_arduino/models/piper/it_IT-paola-medium.onnx",
        config_path: Optional[str] = None,
        language: str = "it-IT",
        use_cuda: bool = False # Piper on python usually runs on CPU (onnxruntime)
    ) -> None:
        self.language = language
        self.model_path = model_path
        self.config_path = config_path or (model_path + ".json")
        
        if not Path(self.model_path).exists():
            print(f"[PiperTTSService] ERRORE: Modello non trovato in {self.model_path}")
            self.voice = None
            return

        print(f"[PiperTTSService] Loading model from {self.model_path}...")
        try:
            # PiperVoice loads the ONNX model
            # use_cuda=False is default and recommended for RPi/CPU
            self.voice = PiperVoice.load(self.model_path, config_path=self.config_path, use_cuda=use_cuda)
            print("[PiperTTSService] Model loaded.")
        except Exception as e:
            print(f"[PiperTTSService] Error loading model: {e}")
            self.voice = None

    def speak(self, text: str, mood: VoiceMood, on_start_audio: Optional[Callable[[], None]] = None) -> None:
        if not text or not text.strip(): return
        if not self.voice:
            print("[PiperTTSService] Voice not initialized.")
            return

        print(f"[PiperTTSService] Generating: '{text}'")

        # Piper is fast enough to generate the whole sentence at once usually.
        # But we can stream to a file and play it.
        
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_wav:
                wav_path = tmp_wav.name
                
                # Generate audio to WAV file
                with wave.open(wav_path, "wb") as wav_file:
                    self.voice.synthesize(text, wav_file)
                
                # Play audio
                if on_start_audio:
                    on_start_audio()
                
                self._play_with_mpv(wav_path)
                
                # Cleanup
                os.remove(wav_path)

        except Exception as e:
            print(f"[PiperTTSService] Generation error: {e}")

    def _play_with_mpv(self, file_path: str):
        try:
            subprocess.run(
                ["mpv", "--no-terminal", file_path],
                check=True
            )
        except Exception as e:
            print(f"[PiperTTSService] Error playing audio: {e}")
