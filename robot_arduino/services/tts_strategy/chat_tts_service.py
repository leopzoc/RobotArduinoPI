from __future__ import annotations
import tempfile
import shutil
import subprocess
import threading
import queue
import re
from pathlib import Path
from typing import Optional, Dict, Callable, List
import sys
import os
import numpy as np

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))
from robot_arduino.services.tts_strategy.tts_service import TTSService
from robot_arduino.model.enums import VoiceMood

try:
    import ChatTTS
    import soundfile as sf
    import torch
except ImportError:
    print("[ChatTTSService] Missing dependencies: pip install ChatTTS soundfile torch")
    ChatTTS = None

class ChatTTSService(TTSService):
    def __init__(self, language: str = "it-IT", voice_name: str | None = None) -> None:
        super().__init__(language=language, voice_name=voice_name)
        
        if ChatTTS is None:
            print("[ChatTTSService] ERROR: ChatTTS library not installed.")
            return

        print(f"[ChatTTSService] Initializing ChatTTS...")
        self.chat = ChatTTS.Chat()
        # Load models (this might download them on first run)
        # compile=False to avoid potential compilation issues on some systems
        self.chat.load(compile=False) 
        print("[ChatTTSService] Model loaded.")

    def _preprocess_text_for_mood(self, text: str, mood: VoiceMood) -> str:
        if not text: return text
        
        # ChatTTS specific tokens (experimental mapping)
        # [laugh] for happiness
        # [uv_break] for pauses/sadness
        
        processed_text = text.strip()
        
        if mood == VoiceMood.HAPPY:
            # Add laughter at the end or beginning? Let's try end.
            processed_text += " [laugh]"
        elif mood == VoiceMood.SAD:
            # Add breaks to simulate slower/sad speech
            # Replace commas with breaks
            processed_text = processed_text.replace(", ", " [uv_break] ").replace(".", " [uv_break] .")
        elif mood == VoiceMood.ANGRY:
            # No specific token, maybe just capitalization for emphasis if it affects prosody
            # or just leave it as is. ChatTTS might not respond to CAPS.
            pass
            
        return processed_text

    def speak(self, text: str, mood: VoiceMood, on_start_audio: Optional[Callable[[], None]] = None) -> None:
        if not text or not text.strip(): return
        if ChatTTS is None: return

        # Preprocess text
        text_processed = self._preprocess_text_for_mood(text, mood)
        
        print(f"[ChatTTSService] Generating ({mood.name}): '{text_processed}'")

        # Generate audio
        # infer returns a list of wavs (numpy arrays)
        # We assume single speaker for now.
        # params_infer_code = ChatTTS.Chat.InferCodeParams(
        #     prompt="[speed_5]" if mood == VoiceMood.HAPPY else "[speed_2]" 
        # )
        
        try:
            # Simple inference
            wavs = self.chat.infer([text_processed])
            
            if not wavs or len(wavs) == 0:
                print("[ChatTTSService] No audio generated.")
                return

            audio_data = wavs[0]
            
            # Save to temp file and play
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                tmp_path = tmp_file.name
                
            # ChatTTS usually outputs 24000Hz
            # audio_data might be a list or numpy array. 
            # If it's a list of arrays, we took the first one.
            # If it's a tensor, we need to convert to numpy.
            if hasattr(audio_data, 'cpu'):
                audio_data = audio_data.cpu().numpy()
            
            # Handle potential shape issues (channels)
            if len(audio_data.shape) > 1:
                audio_data = audio_data.flatten()

            sf.write(tmp_path, audio_data, 24000)
            
            if on_start_audio:
                on_start_audio()
                
            self._play_with_mpv(tmp_path)
            
            # Cleanup
            os.remove(tmp_path)

        except Exception as e:
            print(f"[ChatTTSService] Error during generation: {e}")
            import traceback
            traceback.print_exc()

    def _play_with_mpv(self, file_path: str) -> None:
        if not shutil.which("mpv"): 
            print("mpv non installato!")
            return
        # Flags for low latency
        cmd = ["mpv", "--no-cache", "--untimed", "--no-terminal", "--profile=low-latency", file_path]
        try:
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception: pass

if __name__ == "__main__":
    print("--- Test ChatTTS Service ---")
    tts = ChatTTSService()
    tts.speak("Ciao! Questa è una prova di ChatTTS in italiano.", VoiceMood.HAPPY)
    tts.speak("Sono un po' triste oggi...", VoiceMood.SAD)
