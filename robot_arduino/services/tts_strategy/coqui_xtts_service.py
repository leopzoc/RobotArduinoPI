from __future__ import annotations
import tempfile
import shutil
import subprocess
import threading
import queue
import re
from pathlib import Path
from typing import Optional, Dict, Callable, List
from TTS.api import TTS
import sys
import os

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))
from robot_arduino.services.tts_strategy.tts_service import TTSService
from robot_arduino.model.enums import VoiceMood

class CoquiXTTSService(TTSService):
    def __init__(self, language: str = "it-IT", voice_name: str | None = None, mood_paths: Optional[Dict[VoiceMood, str]] = None, default_speaker_wav: Optional[str] = None, model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2", device: Optional[str] = None) -> None:
        super().__init__(language=language, voice_name=voice_name)
        print(f"[COQUI-XTTS] Caricamento modello {model_name}...")
        self._tts = TTS(model_name)
        if device:
            try:
                self._tts.to(device)
            except Exception:
                pass
        self._mood_paths = mood_paths or {}
        self._default_speaker_wav = default_speaker_wav
        if not self._mood_paths:
            self._discover_mood_files()

    def _discover_mood_files(self):
        base_dir = Path(__file__).parent.parent.parent.parent / "resources" / "moods"
        if not base_dir.exists(): return
        mood_map = {
            VoiceMood.HAPPY: ["adriaFelice-ottimizzato-v2.wav", "happy.wav", "felice.wav", "joy.wav"],
            VoiceMood.SAD: ["adriaTriste-ottimizzato-v2.wav", "sad.wav", "triste.wav", "crying.wav"],
            VoiceMood.ANGRY: ["adriaArrabiata-ottimizzato-v2.wav", "angry.wav", "arrabbiato.wav", "anger.wav"],
            VoiceMood.NEUTRAL: ["Adrianormale-ottimizzato-v2.wav", "neutral.wav", "neutro.wav", "default.wav"],
        }
        for mood, filenames in mood_map.items():
            for fname in filenames:
                fpath = base_dir / fname
                if fpath.exists():
                    print(f"[COQUI-XTTS] Trovato audio per {mood.name}: {fpath.name}")
                    self._mood_paths[mood] = str(fpath)
                    break

    def _preprocess_text_for_mood(self, text: str, mood: VoiceMood) -> str:
        if not text: return text
        if mood == VoiceMood.ANGRY: return text.upper().strip() + "!!!"
        if mood == VoiceMood.SAD: return text.lower().strip().replace("!", ".").replace("?", "...") + "..."
        if mood == VoiceMood.HAPPY and not text.strip().endswith("!"): return text.strip() + "!"
        return text

    def _split_into_sentences(self, text: str) -> List[str]:
        # Split by . ? ! but keep the punctuation
        # This regex splits by punctuation followed by space or end of string
        parts = re.split(r'([.?!]+)', text)
        sentences = []
        # Re-attach punctuation
        for i in range(0, len(parts) - 1, 2):
            s = parts[i].strip()
            p = parts[i+1].strip()
            if s:
                sentences.append(f"{s}{p}")
        # Handle last part if no punctuation
        if len(parts) % 2 != 0 and parts[-1].strip():
            sentences.append(parts[-1].strip())
        return sentences

    def speak(self, text: str, mood: VoiceMood, on_start_audio: Optional[Callable[[], None]] = None) -> None:
        if not text or not text.strip(): return
        
        # Preprocess text
        text_processed = self._preprocess_text_for_mood(text, mood)
        
        # Split into sentences for streaming
        sentences = self._split_into_sentences(text_processed)
        if not sentences: return

        print(f"[COQUI-XTTS] Generazione ({mood.name}): '{text_processed}'")
        print(f" > Text splitted to sentences.\n{sentences}")

        lang_code = self.language.split("-")[0].lower() if self.language else "it"
        speaker_wav = self._mood_paths.get(mood) or self._default_speaker_wav
        if not speaker_wav or not Path(speaker_wav).exists():
            print(f"[COQUI-XTTS] ERRORE: Speaker wav non trovato per {mood}")
            return

        # Queue for playback
        audio_queue = queue.Queue()
        
        # Playback worker thread
        def playback_worker():
            first = True
            while True:
                wav_path = audio_queue.get()
                if wav_path is None: # Sentinel
                    break
                
                if first and on_start_audio:
                    on_start_audio()
                    first = False
                
                self._play_with_mpv(wav_path)
                audio_queue.task_done()

        playback_thread = threading.Thread(target=playback_worker)
        playback_thread.start()

        # Generation loop
        with tempfile.TemporaryDirectory() as tmp_dir:
            try:
                for i, sentence in enumerate(sentences):
                    out_path = Path(tmp_dir) / f"part_{i}.wav"
                    # Generate audio (blocking)
                    # speed=1.2 for faster generation/playback
                    self._tts.tts_to_file(
                        text=sentence, 
                        file_path=str(out_path), 
                        language=lang_code, 
                        speaker_wav=str(speaker_wav), 
                        speed=1.2
                    )
                    # Put in queue for playback
                    audio_queue.put(str(out_path))
            except Exception as e:
                print(f"[COQUI-XTTS] Errore generazione: {e}")
            finally:
                # Signal end of playback
                audio_queue.put(None)
                # Wait for playback to finish before cleaning up temp dir
                playback_thread.join()

    def _play_with_mpv(self, file_path: str) -> None:
        if not shutil.which("mpv"): 
            print("mpv non installato!")
            return
        # Flags for low latency
        cmd = ["mpv", "--no-cache", "--untimed", "--no-terminal", "--profile=low-latency", file_path]
        try:
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception: pass

# ----------------- Test manuale del servizio -----------------
if __name__ == "__main__":
    from robot_arduino.model.enums import VoiceMood
    
    # Configura qui il tuo speaker wav per il test
    speaker_path = "/home/p_leonardo_c/Scrivania/RobotArduinoPI/resources/robot_voice.wav"
    
    # Se non esiste, prova a cercarne uno in resources/moods
    if not os.path.exists(speaker_path):
        # Fallback
        speaker_path = None 

    print("--- Test Coqui XTTS Streaming ---")
    tts = CoquiXTTSService(
        language="it-IT",
        default_speaker_wav=speaker_path,
        device="cuda", # o cpu
    )

    print(">> Test frase lunga (streaming)...")
    long_text = "Ciao! Questa è una prova di streaming. Il robot dovrebbe iniziare a parlare quasi subito, mentre genera il resto della frase in background. Spero funzioni bene!"
    tts.speak(long_text, VoiceMood.HAPPY)
    
    print(">> Test frase corta...")
    tts.speak("Test finito.", VoiceMood.NEUTRAL)
