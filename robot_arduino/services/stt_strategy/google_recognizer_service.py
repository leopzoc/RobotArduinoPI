# robot_arduino/services/stt_strategy/google_recognizer_service.py

from __future__ import annotations

from typing import Optional

from speech_recognition import (
    Recognizer,
    Microphone,
    UnknownValueError,
    RequestError,
    WaitTimeoutError,
)

import os
import sys
import contextlib
import ctypes

# Add project root to sys.path to allow running this script directly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from robot_arduino.services.stt_strategy.recognizer_service import RecognizerService

# Context manager per sopprimere stderr a livello C (ALSA warnings)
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
            # Se non trova libasound, fa nulla
            yield

class GoogleRecognizerService(RecognizerService):
    """
    Implementazione concreta di RecognizerService che usa
    il backend gratuito di Google (speech_recognition.recognize_google).

    Richiede:
    - microfono disponibile
    - connessione Internet
    """

    def __init__(
        self,
        language: str = "it-IT",
        timeout: int | None = None,
        phrase_time_limit: int = 60,
        calibrazione_s: float = 0.8,
    ) -> None:
        super().__init__(language, timeout, phrase_time_limit, calibrazione_s)

        self.recognizer = Recognizer()

        # Parametri per il VAD (start/stop automatico)
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 2.0
        self.recognizer.speech_threshold = 0.4

        self.recognizer.speech_threshold = 0.4

        # Inizializzazione Microfono e Calibrazione (una tantum)
        with no_alsa_error():
            self.mic = Microphone()

        print(f"[GoogleRecognizerService] Inizializzato per la lingua: {self.language}")
        self._calibrate_once()

    def _calibrate_once(self):
        print("[GoogleRecognizerService] Calibrazione rumore (una tantum)...")
        with self.mic as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=self.calibrazione_s)
        print("[GoogleRecognizerService] Calibrazione completata.")

    # ---------- Metodi interni ----------

    def _listen_once(self, timeout: float | None = None):
        """
        Ascolta UNA frase dal microfono e ritorna l'AudioData.
        """
        # Non ricreiamo il mic, usiamo self.mic
        with self.mic as source:
            # print("[GoogleRecognizerService] Parla pure...") # Opzionale, per meno spam
            try:
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout if timeout is not None else self.timeout,
                    phrase_time_limit=self.phrase_time_limit,
                )
                return audio
            except WaitTimeoutError:
                # Con timeout=None non dovrebbe succedere, ma gestiamo comunque
                return None

    def _recognize_audio(self, audio) -> Optional[str]:
        """
        Converte l'audio in testo usando Google.
        """
        if audio is None:
            return None

        try:
            text = self.recognizer.recognize_google(audio, language=self.language)
            print("🗣:", text)
            return text

        except UnknownValueError:
            print("[GoogleRecognizerService] Non ho capito l'audio (silenzio/rumore).")
            return None

        except RequestError as e:
            print(f"[GoogleRecognizerService] Errore di rete/servizio: {e}")
            return None

        except Exception as e:
            print("[GoogleRecognizerService] Errore nel riconoscimento:", e)
            return None

    # ---------- Implementazione Strategy ----------

    def listen_and_recognize(self, timeout: float | None = None) -> Optional[str]:
        """
        Metodo esposto al resto del sistema:
        ascolta + riconosce + ritorna il testo o None.
        """
        audio = self._listen_once(timeout=timeout)
        if audio is None:
            return None
        return self._recognize_audio(audio)


# Piccolo test manuale, se lanci direttamente il file
if __name__ == "__main__":
    recog = GoogleRecognizerService()
    text = recog.listen_and_recognize()
    print("RISULTATO:", text)
