```python
# robot_arduino/services/tts_strategy/local_tts_service.py

from __future__ import annotations

from linecache import clearcache
from os import waitpid
from typing import Optional, Any, Callable

import sys
import os
# Add project root to sys.path to allow running this script directly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

try:
    import pyttsx3
    _PYTTSX3_AVAILABLE = True
except ImportError:
    pyttsx3 = None  # type: ignore
    _PYTTSX3_AVAILABLE = False

from robot_arduino.services.tts_strategy.tts_service import TTSService


class LocalTTSService(TTSService):
    """
    Implementazione locale del TTS **senza emozioni**.

    - Usa pyttsx3 se disponibile (offline, voce di sistema).
    - Se pyttsx3 NON è installato → stampa solo il testo in console.
    - Il parametro `mood` viene completamente ignorato.
    """

    def __init__(self, language: str = "it-IT", voice_name: Optional[str] = None) -> None:
        super().__init__(language, voice_name)

        self._engine = None

        if _PYTTSX3_AVAILABLE:
            self._engine = pyttsx3.init()

            # Se hai passato un nome voce, prova a selezionarla
            if voice_name is not None:
                for voice in self._engine.getProperty("voices"):
                    if voice_name.lower() in voice.name.lower():
                        self._engine.setProperty("voice", voice.id)
                        break

        if not _PYTTSX3_AVAILABLE:
            print("[LocalTTSService] pyttsx3 non disponibile, uso solo output testuale.")

    def _debug_print(self, text: str) -> None:
        print(f"[LOCAL TTS] {text}")

    def speak(self, text: str, mood: Any, on_start_audio: Optional[Callable[[], None]] = None) -> None:
        """
        Pronuncia il testo in locale.
        Il parametro `mood` è accettato ma IGNORATO (voce sempre neutra).
        Può essere enum, stringa, None... non importa.
        """
        if not text or not text.strip():
            return

        # Sempre un minimo di feedback in console
        self._debug_print(text)

        if not self._engine:
            # pyttsx3 non disponibile → mi fermo qui
            return

        # Callback avvio audio (in locale è quasi immediato, ma lo chiamiamo per coerenza)
        if on_start_audio:
            on_start_audio()

        # Nessun cambio di rate/volume in base al mood → voce neutra
        self._engine.say(text)
        self._engine.runAndWait()




# Test manuale
if __name__ == "__main__":
    from robot_arduino.model.enums import VoiceMood

    tts = LocalTTSService()
    tts.speak("Ciao, questa è una prova neutra.", VoiceMood.HAPPY)
    print(1)
    print(2)
    clearcache()
    tts.speak("Ciao, questa è una prova neutra.", VoiceMood.HAPPY)

    tts.speak("Anche se passo SAD, la voce resta uguale.", VoiceMood.SAD)