from __future__ import annotations

import os
import time
from typing import Optional, Callable

import sys
import os
# Add project root to sys.path to allow running this script directly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

#a pagamento
import azure.cognitiveservices.speech as speechsdk

from robot_arduino.model.enums import VoiceMood
from robot_arduino.services.tts_strategy.tts_service import TTSService


class AzureTTSService(TTSService):
    """
    Implementazione TTS basata su Azure Cognitive Services.

    Usa:
    - subscription_key: chiave del servizio Speech
    - region: es. "westeurope", "northeurope", ecc.
    - language: es. "it-IT"
    - voice_name: es. "it-IT-ElsaNeural"

    Il parametro `mood` (VoiceMood) viene usato per scegliere stile/parametri
    di sintesi (es. cheerful, sad, ecc.) quando possibile.
    """

    def __init__(
        self,
        subscription_key: str,
        region: str,
        language: str = "it-IT",
        voice_name: Optional[str] = None,
    ) -> None:
        super().__init__(language, voice_name)

        if not subscription_key or not region:
            raise ValueError("AzureTTSService richiede subscription_key e region.")

        self.subscription_key = subscription_key
        self.region = region

        # Configurazione base di Azure Speech
        speech_config = speechsdk.SpeechConfig(
            subscription=self.subscription_key,
            region=self.region,
        )

        # Lingua e voce
        speech_config.speech_synthesis_language = self.language
        if self.voice_name is not None:
            speech_config.speech_synthesis_voice_name = self.voice_name

        # Synthesizer (none per usare speaker di default)
        # Usiamo esplicitamente lo speaker di default
        audio_config = speechsdk.audio.AudioOutputConfig(use_default_speaker=True)

        self.synthesizer = speechsdk.SpeechSynthesizer(
            speech_config=speech_config,
            audio_config=audio_config,
        )

    # ---------- Helper per il mood ----------

    def _mood_to_style(self, mood: VoiceMood) -> str | None:
        """
        Converte il mood in uno 'style' di Azure (quando disponibile).

        NB: gli style supportati dipendono dalla voce scelta.
        Alcuni comuni:
        - 'cheerful'
        - 'sad'
        - 'angry'
        - 'empathetic'
        - 'calm'
        """
        mood_name = mood.name.upper()

        if mood_name == "HAPPY":
            return "cheerful"
        if mood_name == "SAD":
            return "sad"
        if mood_name == "ANGRY":
            return "angry"
        if mood_name in ("NEUTRAL", "DEFAULT"):
            return None

        # fallback: nessuno style specifico
        return None

    def _build_ssml(self, text: str, mood: VoiceMood) -> str:
        """
        Costruisce SSML per Azure, usando voice + style (se definito).
        Se non hai impostato `voice_name`, usa solo <speak> semplice.
        """
        style = self._mood_to_style(mood)

        if self.voice_name is None and style is None:
            # Caso semplice: niente voce specifica, niente stile
            return f"""
<speak version="1.0" xml:lang="{self.language}">
  <voice xml:lang="{self.language}">
    {text}
  </voice>
</speak>
""".strip()

        if self.voice_name is None and style is not None:
            # Style senza voce esplicita (usa voce di default)
            return f"""
<speak version="1.0" xml:lang="{self.language}">
  <voice xml:lang="{self.language}">
    <mstts:express-as style="{style}">
      {text}
    </mstts:express-as>
  </voice>
</speak>
""".strip()

        # Caso con voice_name definita
        if style is None:
            return f"""
<speak version="1.0" xml:lang="{self.language}"
       xmlns:mstts="https://www.w3.org/2001/mstts"
       xmlns="http://www.w3.org/2001/10/synthesis">
  <voice name="{self.voice_name}">
    {text}
  </voice>
</speak>
""".strip()

        # Caso completo: voice_name + style
        return f"""
<speak version="1.0" xml:lang="{self.language}"
       xmlns:mstts="https://www.w3.org/2001/mstts"
       xmlns="http://www.w3.org/2001/10/synthesis">
  <voice name="{self.voice_name}">
    <mstts:express-as style="{style}">
      {text}
    </mstts:express-as>
  </voice>
</speak>
""".strip()

    # ---------- Metodo principale ----------

    def speak(self, text: str, mood: VoiceMood, on_start_audio: Optional[Callable[[], None]] = None) -> None:
        """
        Pronuncia il testo usando Azure TTS.
        Il `mood` viene tradotto in stile vocale, se possibile.
        """

        if not text or not text.strip():
            return

        ssml = self._build_ssml(text, mood)

        try:
            print(f"[AzureTTS] Synth: mood={mood.name}, text='{text}'")
            
            # Callback avvio audio (Azure è un po' black box, chiamiamo prima di speak_ssml_async)
            if on_start_audio:
                on_start_audio()

            result = self.synthesizer.speak_ssml_async(ssml).get()

            print("[AzureTTS] Result reason:", result.reason)

            if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                print("[AzureTTS] Sintesi completata con successo.")
                return

            if result.reason == speechsdk.ResultReason.Canceled:
                cancellation_details = result.cancellation_details
                print("[AzureTTS] Sintesi annullata:", cancellation_details.reason)
                if cancellation_details.error_details:
                    print("[AzureTTS] Dettagli errore:", cancellation_details.error_details)

        except Exception as e:
            print("[AzureTTS] Eccezione durante la sintesi:", e)


if __name__ == "__main__":
    subscription_key = ""
    region = ""  # o la tua region

    tts = AzureTTSService(
        subscription_key=subscription_key,
        region=region,
        language="it-IT",
        voice_name="es-MX-JorgeNeural",
    )

    tts.speak("Ciao, questa è una prova neutra.", VoiceMood.NEUTRAL)
    time.sleep(0.3)

    tts.speak("Ciao, questa è una prova felice!", VoiceMood.HAPPY)
    time.sleep(0.3)

    tts.speak("Ciao, purtroppo oggi sono molto triste.", VoiceMood.SAD)
    time.sleep(0.3)

    tts.speak("Ehi, adesso sono davvero arrabbiato!", VoiceMood.ANGRY)
