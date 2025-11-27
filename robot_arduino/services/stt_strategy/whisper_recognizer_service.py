from __future__ import annotations
import os
import sys
import contextlib
import ctypes
import numpy as np
from typing import Optional

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from robot_arduino.services.stt_strategy.recognizer_service import RecognizerService
from speech_recognition import (
    Recognizer,
    Microphone,
    WaitTimeoutError,
    AudioData
)

try:
    from faster_whisper import WhisperModel
except ImportError:
    print("[WhisperRecognizerService] Missing 'faster-whisper'. Install it via pip.")
    WhisperModel = None

# Context manager to suppress ALSA warnings
@contextlib.contextmanager
def no_alsa_error():
    try:
        asound = ctypes.cdll.LoadLibrary('libasound.so')
        asound.snd_lib_error_set_handler(None)
        yield
    except OSError:
        try:
            asound = ctypes.cdll.LoadLibrary('libasound.so.2')
            asound.snd_lib_error_set_handler(None)
            yield
        except OSError:
            yield

class WhisperRecognizerService(RecognizerService):
    """
    STT Service using local Whisper model (faster-whisper).
    Uses speech_recognition for VAD and recording.
    """

    def __init__(
        self,
        language: str = "it", # Whisper uses 2-letter codes usually
        model_size: str = "small", # tiny, base, small, medium, large
        device: str = "cpu", # Forced to CPU to save GPU for Chatterbox
        compute_type: str = "float16", # int8, float16
        timeout: int | None = None,
        phrase_time_limit: int = 60,
        calibrazione_s: float = 1.0,
        pause_threshold: float = 1.5, # Increased default for better stability
        energy_threshold: int = 300, # Default starting point
        dynamic_energy_threshold: bool = True
    ) -> None:
        super().__init__(language, timeout, phrase_time_limit, calibrazione_s)
        
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        
        # Initialize Recorder
        self.recognizer = Recognizer()
        self.recognizer.dynamic_energy_threshold = dynamic_energy_threshold
        self.recognizer.energy_threshold = energy_threshold
        self.recognizer.pause_threshold = pause_threshold # Critical for "cutting off" issue
        self.recognizer.phrase_threshold = 0.3
        self.recognizer.non_speaking_duration = 0.5

        # Initialize Microphone
        with no_alsa_error():
            self.mic = Microphone()

        print(f"[WhisperRecognizerService] Initializing Microphone & Calibration ({calibrazione_s}s)...")
        self._calibrate_once()

        # Initialize Whisper Model
        if WhisperModel:
            print(f"[WhisperRecognizerService] Loading Whisper model '{model_size}' on {device}...")
            try:
                self.model = WhisperModel(model_size, device=device, compute_type=compute_type)
                print("[WhisperRecognizerService] Model loaded.")
            except Exception as e:
                print(f"[WhisperRecognizerService] Error loading model: {e}")
                self.model = None
        else:
            self.model = None

    def _calibrate_once(self):
        with self.mic as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=self.calibrazione_s)
        print(f"[WhisperRecognizerService] Calibration complete. Energy threshold: {self.recognizer.energy_threshold}")

    def listen_and_recognize(self, timeout: float | None = None) -> Optional[str]:
        """
        Captures audio and transcribes it using Whisper.
        """
        if not self.model:
            print("[WhisperRecognizerService] Model not loaded.")
            return None

        # 1. Capture Audio
        audio_data = self._listen_once(timeout)
        if not audio_data:
            return None

        # 2. Transcribe
        return self._transcribe_audio(audio_data)

    def _listen_once(self, timeout: float | None = None) -> Optional[AudioData]:
        with self.mic as source:
            try:
                # print("[WhisperRecognizerService] Listening...")
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout if timeout is not None else self.timeout,
                    phrase_time_limit=self.phrase_time_limit
                )
                return audio
            except WaitTimeoutError:
                return None
            except Exception as e:
                print(f"[WhisperRecognizerService] Recording error: {e}")
                return None

    def _transcribe_audio(self, audio_data: AudioData) -> Optional[str]:
        try:
            # Convert AudioData to numpy array for Whisper
            # AudioData contains raw bytes (PCM). Whisper expects float32 numpy array.
            
            # 1. Get raw data
            wav_bytes = audio_data.get_wav_data(convert_rate=16000, convert_width=2)
            
            # 2. Convert to numpy
            # Skip header (44 bytes for WAV)
            import io
            import soundfile as sf
            
            # Use soundfile to read the WAV bytes from memory
            with io.BytesIO(wav_bytes) as wav_io:
                audio_array, sampling_rate = sf.read(wav_io)
            
            # Ensure float32 for ONNX Runtime
            audio_array = audio_array.astype(np.float32)
            
            # 3. Transcribe
            # segments is a generator
            segments, info = self.model.transcribe(
                audio_array, 
                beam_size=5, 
                language=self.language if len(self.language)==2 else "it",
                vad_filter=True # Whisper has its own VAD filter too
            )
            
            text_segments = [segment.text for segment in segments]
            full_text = " ".join(text_segments).strip()
            
            if full_text:
                print(f"🗣 [Whisper]: {full_text}")
                return full_text
            else:
                return None

        except Exception as e:
            print(f"[WhisperRecognizerService] Transcription error: {e}")
            return None

if __name__ == "__main__":
    print("--- Test Whisper Service ---")
    service = WhisperRecognizerService(model_size="tiny", pause_threshold=2.0)
    print("Speak now...")
    while True:
        try:
            res = service.listen_and_recognize(timeout=None)
            if res:
                print(f"Result: {res}")
        except KeyboardInterrupt:
            break
