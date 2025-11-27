# robot_arduino/services/tts_strategy/tts_service.py

from __future__ import annotations

from abc import ABC, abstractmethod

from robot_arduino.model.enums import VoiceMood


from typing import Callable, Optional

class TTSService(ABC):
    """
    Strategy base per la sintesi vocale (TTS).

    Implementazioni possibili:
    - TTS locale (es. pyttsx3)
    - Azure Cognitive Services
    - altri backend cloud/locali
    """

    def __init__(self, language: str = "it-IT", voice_name: str | None = None) -> None:
        self.language = language
        self.voice_name = voice_name

    @abstractmethod
    def speak(self, text: str, mood: VoiceMood, on_start_audio: Optional[Callable[[], None]] = None) -> None:
        """
        Pronuncia il testo con un certo "mood" vocale.
        Deve essere implementato dalle sottoclassi.
        
        :param text: Il testo da pronunciare
        :param mood: L'emozione (VoiceMood)
        :param on_start_audio: Callback opzionale da chiamare QUANDO INIZIA L'AUDIO (non prima della generazione)
        """
        raise NotImplementedError

    def cleanup(self) -> None:
        """
        Esegue operazioni di pulizia (es. chiusura processi, socket, ecc.)
        prima della chiusura dell'applicazione.
        """
        pass
