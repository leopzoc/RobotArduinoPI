# robot_arduino/services/tts_strategy/coqui_xtts_service.py

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Optional

from TTS.api import TTS
from playsound import playsound

from robot_arduino.services.tts_strategy.tts_service import TTSService
from robot_arduino.model.enums import VoiceMood


class CoquiXTTSService(TTSService):
    """
    Implementazione TTS basata su Coqui XTTS v2.

    - Gratis e offline.
    - Multilingua, incluso italiano.
    - Usa il parametro `mood` (VoiceMood) per scegliere l'emozione.
    """

    def __init__(
        self,
        language: str = "it-IT",
        voice_name: str | None = None,  # non usato da XTTS, ma lasciato per coerenza
        speaker_wav: Optional[str] = None,
        model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2",
        device: Optional[str] = None,   # es. "cuda" o "cpu"
    ) -> None:
        super().__init__(language=language, voice_name=voice_name)

        # Carica il modello Coqui TTS
        self._tts = TTS(model_name)

        # Se è specificato un device, prova a spostare il modello
        if device is not None:
            try:
                self._tts.to(device)
            except Exception:
                # Se fallisce, rimane sul device di default
                pass

        # File audio di riferimento per clonare una voce (3–6 secondi)
        self._speaker_wav: Optional[Path] = Path(speaker_wav) if speaker_wav else None

    # ----------------- API Strategy: speak(text, mood) -----------------

    def speak(self, text: str, mood: VoiceMood) -> None:
        """
        Genera e riproduce il parlato con XTTS v2.

        :param text: testo da pronunciare
        :param mood: VoiceMood (NEUTRAL, HAPPY, SAD, ANGRY)
        """
        if not text or not text.strip():
            return

        lang_code = self._normalize_language(self.language)
        emotion = self._map_mood_to_emotion(mood)

        # Creiamo un file temporaneo WAV
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_path = Path(tmp_dir) / "tts_output.wav"

            kwargs: dict[str, object] = {
                "text": text,
                "file_path": str(out_path),
                "language": lang_code,
            }

            if self._speaker_wav is not None:
                kwargs["speaker_wav"] = str(self._speaker_wav)

            if emotion is not None:
                kwargs["emotion"] = emotion

            # Sintesi su file
            self._tts.tts_to_file(**kwargs)

            # Riproduzione audio (bloccante)
            playsound(str(out_path))

    # ----------------- Metodi di utilità interni -----------------

    @staticmethod
    def _normalize_language(language: str) -> str:
        """
        Converte 'it-IT' -> 'it', 'en-US' -> 'en', ecc.
        XTTS accetta codici tipo 'it', 'en', ...
        """
        if not language:
            return "it"
        return language.split("-")[0].lower()

    @staticmethod
    def _map_mood_to_emotion(mood: VoiceMood) -> Optional[str]:
        """
        Mappa il nostro VoiceMood alle etichette emotion di XTTS.
        """
        mapping: dict[VoiceMood, str] = {
            VoiceMood.NEUTRAL: "Neutral",
            VoiceMood.HAPPY:   "Happy",
            VoiceMood.SAD:     "Sad",
            VoiceMood.ANGRY:   "Angry",
        }
        return mapping.get(mood, "Neutral")


# ----------------- Test manuale del servizio -----------------

if __name__ == "__main__":
    from robot_arduino.model.enums import VoiceMood

    # Se hai un file con la tua voce (3–6 sec), mettilo qui.
    # Altrimenti lascia None per usare la voce di default del modello.
    speaker_path = None  # es: "/percorso/al/tuo_speaker.wav"

    tts = CoquiXTTSService(
        language="it-IT",
        speaker_wav=speaker_path,
        device="cpu",   # oppure "cuda" se hai GPU
    )

    tts.speak("Ciao, questa è una prova neutra.", VoiceMood.NEUTRAL)
    tts.speak("Ciao, questa è una prova felice!", VoiceMood.HAPPY)
    tts.speak("Ciao, purtroppo oggi sono molto triste.", VoiceMood.SAD)
    tts.speak("Ehi, adesso sono davvero arrabbiato!", VoiceMood.ANGRY)

