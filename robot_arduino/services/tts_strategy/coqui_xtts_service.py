# robot_arduino/services/tts_strategy/coqui_xtts_service.py

from __future__ import annotations

import tempfile
import shutil
import subprocess
from pathlib import Path
from typing import Optional, Dict

from TTS.api import TTS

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
            voice_name: str | None = None,
            mood_paths: Optional[Dict[VoiceMood, str]] = None,
            default_speaker_wav: Optional[str] = None,
            model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2",
            device: Optional[str] = None,
    ) -> None:
        super().__init__(language=language, voice_name=voice_name)

        # Carica il modello Coqui TTS
        print(f"[COQUI-XTTS] Caricamento modello {model_name}...")
        self._tts = TTS(model_name)

        if device is not None:
            try:
                self._tts.to(device)
            except Exception:
                pass

        # Mappa mood -> file wav per clonare lo stile/emozione
        self._mood_paths = mood_paths or {}
        self._default_speaker_wav = default_speaker_wav

    def speak(self, text: str, mood: VoiceMood) -> None:
        """
        Genera e riproduce il parlato con XTTS v2 usando mpv.
        Clona lo stile dal file wav associato al mood.
        """
        if not text or not text.strip():
            return

        lang_code = self._normalize_language(self.language)

        # Recupera il file audio di riferimento per questo mood
        speaker_wav = self._mood_paths.get(mood)
        if not speaker_wav:
            # Fallback al default se c'è
            speaker_wav = self._default_speaker_wav

        if not speaker_wav:
            print(
                f"[COQUI-XTTS] ERRORE: Nessun file audio di riferimento (speaker_wav) per mood={mood} e nessun default.")
            return

        # Verifica esistenza file
        if not Path(speaker_wav).exists():
            print(f"[COQUI-XTTS] ERRORE: Il file audio {speaker_wav} non esiste.")
            return

        # Creiamo un file temporaneo WAV
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_path = Path(tmp_dir) / "tts_output.wav"

            # XTTS v2: cloniamo lo stile dal file wav
            # Non usiamo 'emotion' perché XTTS v2 funziona clonando l'audio di input
            self._tts.tts_to_file(
                text=text,
                file_path=str(out_path),
                language=lang_code,
                speaker_wav=str(speaker_wav)
            )

            # Riproduzione con mpv (bassa latenza)
            self._play_with_mpv(str(out_path))

    def _play_with_mpv(self, file_path: str) -> None:
        if not shutil.which("mpv"):
            print("[COQUI-XTTS] Errore: mpv non trovato. Installalo per riprodurre l'audio.")
            return

        # Flag ottimizzati per velocità
        cmd = [
            "mpv",
            "--no-cache",
            "--untimed",
            "--no-terminal",
            "--profile=low-latency",
            file_path
        ]
        try:
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception as e:
            print(f"[COQUI-XTTS] Errore esecuzione mpv: {e}")

    @staticmethod
    def _normalize_language(language: str) -> str:
        """
        Converte 'it-IT' -> 'it', 'en-US' -> 'en', ecc.
        """
        if not language:
            return "it"
        return language.split("-")[0].lower()


# ----------------- Test manuale del servizio -----------------

if __name__ == "__main__":
    from robot_arduino.model.enums import VoiceMood

    # ESEMPIO DI CONFIGURAZIONE
    # Per ottenere "ottime emozioni", devi registrare o scaricare brevi file wav (3-6 sec)
    # dove la voce parla con quel tono specifico.

    # Sostituisci questi percorsi con i tuoi file reali!
    mood_files = {
        VoiceMood.NEUTRAL: "/path/to/neutral_sample.wav",
        VoiceMood.HAPPY: "/path/to/happy_sample.wav",
        VoiceMood.SAD: "/path/to/sad_sample.wav",
        VoiceMood.ANGRY: "/path/to/angry_sample.wav",
    }

    # File di default se manca un mood specifico
    default_wav = "/path/to/neutral_sample.wav"

    print("--- Test Coqui XTTS ---")
    print("Nota: Assicurati di aver impostato i percorsi dei file wav in 'mood_files'!")

    tts = CoquiXTTSService(
        language="it-IT",
        mood_paths=mood_files,
        default_speaker_wav=default_wav,
        device="cpu",  # usa "cuda" se hai una GPU NVIDIA
    )

    # tts.speak("Ciao, questa è una prova neutra.", VoiceMood.NEUTRAL)
    # tts.speak("Evviva! Sono felicissimo di funzionare!", VoiceMood.HAPPY)

# ----------------- Test manuale del servizio -----------------

if __name__ == "__main__":
    from robot_arduino.model.enums import VoiceMood

    # Se hai un file con la tua voce (3–6 sec), mettilo qui.
    # Altrimenti lascia None per usare la voce di default del modello.
    speaker_path = "/home/p_leonardo_c/Scrivania/RobotArduinoPI/resources/voce_robot.wav"  # es: "/percorso/al/tuo_speaker.wav"

    tts = CoquiXTTSService(
        language="it-IT",
        default_speaker_wav=speaker_path,
        device="cuda",   # oppure "cuda" se hai GPU
    )

    tts.speak("Ciao, questa è una prova neutra.", VoiceMood.NEUTRAL)
    tts.speak("Ciao, questa è una prova felice!", VoiceMood.HAPPY)
    tts.speak("Ciao, purtroppo oggi sono molto triste.", VoiceMood.SAD)
    tts.speak("Ehi, adesso sono davvero arrabbiato!", VoiceMood.ANGRY)

