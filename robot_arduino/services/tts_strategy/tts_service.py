# robot_arduino/services/tts_strategy/tts_service.py

from __future__ import annotations

from abc import ABC, abstractmethod

from robot_arduino.model.enums import VoiceMood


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
    def speak(self, text: str, mood: VoiceMood) -> None:
        """
        Pronuncia il testo con un certo "mood" vocale.
        Deve essere implementato dalle sottoclassi.
        """
        raise NotImplementedError
