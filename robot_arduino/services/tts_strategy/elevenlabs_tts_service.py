from __future__ import annotations

import os
from typing import Optional, Iterable

from elevenlabs.client import ElevenLabs
from elevenlabs import VoiceSettings
from elevenlabs.play import play  # helper ufficiale per riprodurre audio

from robot_arduino.services.tts_strategy.tts_service import TTSService
from robot_arduino.model.enums import VoiceMood


class ElevenLabsTTSService(TTSService):
    """
    Strategy TTS basata su ElevenLabs (nuovo SDK Python).

    - speak(..) --> genera audio e lo riproduce
    - synthesize_to_bytes(..) --> ritorna i bytes dell'audio per usi custom
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        language: str = "it-IT",
        voice_id: Optional[str] = None,
        model_id: str = "eleven_v3",
    ) -> None:
        super().__init__(language=language, voice_name=voice_id)

        api_key = api_key or os.getenv("ELEVENLABS_API_KEY")
        if not api_key:
            raise ValueError(
                "Devi inserire la API Key di ElevenLabs (parametro api_key o env ELEVENLABS_API_KEY)."
            )

        if voice_id is None:
            raise ValueError("Devi specificare un voice_id di ElevenLabs.")

        self._client = ElevenLabs(api_key=api_key)
        self._voice_id = voice_id
        self._model_id = model_id

    # --------- API pubblica ---------

    def speak(self, text: str, mood: VoiceMood) -> None:
        """
        Genera e riproduce la voce ElevenLabs con il mood richiesto.
        """
        print(f"[ELEVENLABS] speak() chiamato. mood={mood}, text='{text}'")
        audio = self._synthesize(text, mood)
        if audio is None:
            print("[ELEVENLABS] Nessun audio generato")
            return

        print("[ELEVENLABS] Audio generato, chiamo play()")
        try:
            play(audio)
            print("[ELEVENLABS] play() finito senza eccezioni")
        except Exception as e:
            print(f"[ELEVENLABS] Errore in play(): {e}")

        # riproduzione interna al processo Python (usa mpv/ffmpeg se serve)
        play(audio)

    def synthesize_to_bytes(self, text: str, mood: VoiceMood) -> bytes:
        """
        Genera l'audio e restituisce i bytes (senza riprodurlo).
        """
        audio = self._synthesize(text, mood)
        if audio is None:
            return b""

        # audio può essere bytes o un iterable di chunk di bytes
        if isinstance(audio, (bytes, bytearray)):
            return bytes(audio)

        if isinstance(audio, Iterable):
            return b"".join(audio)

        raise TypeError(f"Formato audio non riconosciuto: {type(audio)}")
    # --------- interno ---------

    def _synthesize(self, text: str, mood: VoiceMood):
        if not text or not text.strip():
            return None

        settings = self._settings_for_mood(mood)

        # 👇 per eleven_v3 NON usiamo previous_text / next_text
        text_with_mood = self._build_text_for_mood(text, mood)

        audio = self._client.text_to_speech.convert(
            voice_id=self._voice_id,
            model_id=self._model_id,
            output_format="mp3_44100_128",
            text=text_with_mood,
        )
        return audio

    @staticmethod
    def _settings_for_mood(mood: VoiceMood) -> VoiceSettings:
        if mood == VoiceMood.HAPPY:
            return VoiceSettings(
                stability=0.0,  # massimo caos emotivo
                similarity_boost=0,
                style=1.0,
                use_speaker_boost=True,
                speed=1.40,
            )
        if mood == VoiceMood.SAD:
            return VoiceSettings(
                stability=0.0,
                similarity_boost=0.0,
                style=1.0,
                use_speaker_boost=True,
                speed=0.30,  # lentissimo e trascinato
            )
        if mood == VoiceMood.ANGRY:
            return VoiceSettings(
                stability=0.0,  # il più instabile possibile
                similarity_boost=0.0,
                style=1.0,
                use_speaker_boost=True,
                speed=1.40,  # molto veloce + aggressivo
            )

        # NEUTRAL
        return VoiceSettings(
            stability=1.0,  # iper-stabile, vuoto emotivo
            similarity_boost=0.0,
            style=0.0,
            use_speaker_boost=False,
            speed=1.0,
        )

    @staticmethod
    def _build_text_for_mood(text: str, mood: VoiceMood) -> str:
        """
        Per eleven_v3 usiamo 'audio tags' inline nel testo
        per esagerare le emozioni (non usiamo next_text).
        """
        if mood == VoiceMood.HAPPY:
            prefix = "[PARLA COME SE FOSSE ELETTRIZZATO, TROPPO FELICE PER CONTENERSI, RIDENDO, GRIDA DI GIOIA, SALTA DI ENTUSIASMO, VOCE PIENA DI ENERGIA ESPLOSA]"
        elif mood == VoiceMood.SAD:
            prefix = "[PARLA COME SE FOSSE DISTRUTTO, CON VOCE ROTTISSIMA, SOSPIRI PROFONDI, LAMENTO DRAMMATICO, TONO LENTISSIMO E PESANTE, ESAGERATAMENTE EMOTIVO]"
        elif mood == VoiceMood.ANGRY:
            prefix = "[PARLA COME SE FOSSE INFURIATO OLTRE OGNI LIMITE, URLA, RUGGISCE, TONO TAGLIENTE, RESPIRA FORTE, ESPLODE DI FRUSTRAZIONE]"
        else:
            prefix = ""

        return prefix + text


if __name__ == "__main__":
    from robot_arduino.model.enums import VoiceMood

    # MOLTO IMPORTANTE: qui metti la chiave, NON dentro os.getenv(...)
    API_KEY = "7fbf39654f4034e31f75fba912782b8e501e8ff37775a7fad46df00c147806c5"       # oppure lascia None e usa la variabile d'ambiente ELEVENLABS_API_KEY
    VOICE_ID = "sKbNSlHXq99bttvf8rRF"         # la voce italiana che hai scelto

    tts = ElevenLabsTTSService(
        api_key=API_KEY,
        voice_id=VOICE_ID,
        language="it-IT",
    )

    tts.speak("Ciao, questa è una prova neutra.", VoiceMood.NEUTRAL)
    tts.speak("Ehi, sono molto felice di vederti!", VoiceMood.HAPPY)
    tts.speak("Oggi mi sento un po' triste...", VoiceMood.SAD)
    tts.speak("Attento, adesso sono arrabbiato!", VoiceMood.ANGRY)

    # Esempio uso bytes:
    #audio_bytes = tts.synthesize_to_bytes("Questa la mando al robot.", VoiceMood.NEUTRAL)
    #print(f"Ho generato {len(audio_bytes)} byte di audio.")
