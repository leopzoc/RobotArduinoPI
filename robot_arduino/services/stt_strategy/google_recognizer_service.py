# robot_arduino/services/stt_strategy/google_recognizer_service.py

from __future__ import annotations

from typing import Optional

from speech_recognition import (
    Recognizer,
    Microphone,
    UnknownValueError,
    RequestError,
)

from robot_arduino.services.stt_strategy.recognizer_service import RecognizerService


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
        timeout: int = 5,
        phrase_time_limit: int = 12,
        calibrazione_s: float = 0.8,
    ) -> None:
        super().__init__(language, timeout, phrase_time_limit, calibrazione_s)

        self.recognizer = Recognizer()

        # Parametri per il VAD (start/stop automatico)
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.6
        self.recognizer.speech_threshold = 0.4

        print(f"[GoogleRecognizerService] Inizializzato per la lingua: {self.language}")

    # ---------- Metodi interni ----------

    def _listen_once(self):
        """
        Ascolta UNA frase dal microfono e ritorna l'AudioData.
        """
        with Microphone() as source:
            print("[GoogleRecognizerService] Calibrazione rumore...")
            self.recognizer.adjust_for_ambient_noise(
                source,
                duration=self.calibrazione_s,
            )
            print("[GoogleRecognizerService] Parla pure...")
            audio = self.recognizer.listen(
                source,
                timeout=self.timeout,              # quanto aspetta che inizi a parlare
                phrase_time_limit=self.phrase_time_limit,  # durata max frase
            )
            return audio

    def _recognize_audio(self, audio) -> Optional[str]:
        """
        Converte l'audio in testo usando Google.
        """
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

    def listen_and_recognize(self) -> Optional[str]:
        """
        Metodo esposto al resto del sistema:
        ascolta + riconosce + ritorna il testo o None.
        """
        audio = self._listen_once()
        return self._recognize_audio(audio)


# Piccolo test manuale, se lanci direttamente il file
if __name__ == "__main__":
    recog = GoogleRecognizerService()
    text = recog.listen_and_recognize()
    print("RISULTATO:", text)
