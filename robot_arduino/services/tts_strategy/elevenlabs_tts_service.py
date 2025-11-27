from __future__ import annotations

import os
import shutil
import subprocess
from typing import Optional, Iterable, Callable

import sys
import os
# Add project root to sys.path to allow running this script directly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from elevenlabs.client import ElevenLabs
from elevenlabs import VoiceSettings
from elevenlabs.play import play, stream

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

    def speak(self, text: str, mood: VoiceMood, on_start_audio: Optional[Callable[[], None]] = None) -> None:
        """
        Genera e riproduce la voce ElevenLabs con il mood richiesto.
        Usa lo streaming per ridurre la latenza.
        """
        print(f"[ELEVENLABS] speak() chiamato. mood={mood}, text='{text}'")

        # _synthesize ora ritorna un generatore (stream) se stream=True
        audio_stream = self._synthesize(text, mood, stream=True)

        if audio_stream is None:
            print("[ELEVENLABS] Nessun audio generato")
            return

        print("[ELEVENLABS] Audio stream generato, provo stream()")
        
        # Callback avvio audio (lo stream è pronto a partire)
        if on_start_audio:
            on_start_audio()

        try:
            # Usa implementazione custom mpv per minor latenza
            self._stream_audio_mpv(audio_stream)
            print("[ELEVENLABS] stream() finito senza eccezioni")
        except Exception as e:
            print(f"[ELEVENLABS] Errore generico in stream(): {e}")
            # Fallback? Magari no, se vogliamo velocità estrema meglio fallire che aspettare play()
            # Ma se manca mpv, _stream_audio_mpv solleva ValueError, quindi potremmo gestire quello.
            if "mpv non trovato" in str(e):
                print("[ELEVENLABS] Fallback a play() standard")
                play(audio_stream)

    def synthesize_to_bytes(self, text: str, mood: VoiceMood) -> bytes:
        """
        Genera l'audio e restituisce i bytes (senza riprodurlo).
        In questo caso NON usiamo lo streaming per avere tutto il buffer.
        """
        # Qui stream=False perché vogliamo tutti i bytes subito
        audio = self._synthesize(text, mood, stream=False)

        if audio is None:
            return b""

        # audio può essere bytes o un iterable di chunk di bytes
        if isinstance(audio, (bytes, bytearray)):
            return bytes(audio)

        if isinstance(audio, Iterable):
            return b"".join(audio)

        raise TypeError(f"Formato audio non riconosciuto: {type(audio)}")

    # --------- interno ---------

    def _synthesize(self, text: str, mood: VoiceMood, stream: bool = False):
        if not text or not text.strip():
            return None

        # 👇 per eleven_v3 / turbo NON usiamo previous_text / next_text
        text_with_mood = self._build_text_for_mood(text, mood)

        # optimize_streaming_latency:
        # 0 = default
        # 1 = normal latency (50% latency reduction)
        # 2 = strong latency (75% latency reduction)
        # 3 = max latency (max reduction, quality might degrade)
        # 4 = max latency (even more aggressive)

        # NOTE: optimize_streaming_latency is NOT supported by 'eleven_v3'
        request_kwargs = {
            "voice_id": self._voice_id,
            "model_id": self._model_id,
            "output_format": "ulaw_8000",  # <-- FORMATO PIÙ LEGGERO (32kbps)
            "text": text_with_mood,
        }

        if self._model_id != "eleven_v3":
            request_kwargs["optimize_streaming_latency"] = 3 if stream else 0

        if stream:
            return self._client.text_to_speech.stream(**request_kwargs)
        else:
            return self._client.text_to_speech.convert(**request_kwargs)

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

    def _stream_audio_mpv(self, audio_stream: Iterable[bytes]) -> None:
        """
        Streaming custom verso mpv con flag per bassissima latenza.
        """
        if not shutil.which("mpv"):
            raise ValueError("mpv non trovato. Installalo per lo streaming.")

        # Flag ottimizzati per velocità su WSL/Linux
        mpv_command = [
            "mpv",
            "--no-cache",
            "--untimed",
            "--no-terminal",
            "--profile=low-latency",
            "--audio-buffer=0",  # Minimizza buffer audio
            "--",
            "-"
        ]

        # Avvia mpv in subprocess
        process = subprocess.Popen(
            mpv_command,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        try:
            for chunk in audio_stream:
                if chunk:
                    process.stdin.write(chunk)
                    process.stdin.flush()
        except BrokenPipeError:
            # mpv chiuso o crashato
            pass
        except Exception as e:
            print(f"[ELEVENLABS] Errore scrittura stream mpv: {e}")
        finally:
            if process.stdin:
                try:
                    process.stdin.close()
                except:
                    pass
            process.wait()


if __name__ == "__main__":
    from robot_arduino.model.enums import VoiceMood

    # MOLTO IMPORTANTE: qui metti la chiave, NON dentro os.getenv(...)
    API_KEY = "7fbf39654f4034e31f75fba912782b8e501e8ff37775a7fad46df00c147806c5"  # oppure lascia None e usa la variabile d'ambiente ELEVENLABS_API_KEY
    VOICE_ID = "sKbNSlHXq99bttvf8rRF"  # la voce italiana che hai scelto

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
    # audio_bytes = tts.synthesize_to_bytes("Questa la mando al robot.", VoiceMood.NEUTRAL)
    # print(f"Ho generato {len(audio_bytes)} byte di audio.")
