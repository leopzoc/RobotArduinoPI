# main.py
from time import sleep
import os

from robot_arduino.robot_client import RobotClient
from robot_arduino.robot_brain import RobotBrain
from robot_arduino.model.enums import VoiceMood

from robot_arduino.services.stt_strategy.google_recognizer_service import GoogleRecognizerService
from robot_arduino.services.llm.deepseek_llm_service import DeepSeekLLMService
from robot_arduino.services.llm.gemini_llm_service import GeminiLLMService
from robot_arduino.services.tts_strategy.coqui_xtts_service import CoquiXTTSService
from robot_arduino.services.tts_strategy.elevenlabs_tts_service import ElevenLabsTTSService


def main() -> None:
    print("=== Avvio robot ===")

    # 1) Arduino
    robot = RobotClient(port="/dev/ttyACM0")  # cambia la porta se serve
    robot.connect()

    # 2) STT
    recognizer = GoogleRecognizerService(language="it-IT")

    # --- CONFIGURAZIONE SERVIZI ---
    # Scegli quale LLM usare: "GEMINI" o "DEEPSEEK"
    SELECTED_LLM = "DEEPSEEK"
    # Scegli quale TTS usare: "ELEVENLABS" o "COQUI"
    SELECTED_TTS = "COQUI"
    # ------------------------------

    # 3) LLM
    llm = None
    if SELECTED_LLM == "GEMINI":
        gemini_key = os.getenv("GEMINI_API_KEY")
        if not gemini_key:
            print("⚠️  GEMINI_API_KEY non trovata nelle variabili d'ambiente.")
            gemini_key = input("Inserisci la tua Gemini API Key: ").strip()
        llm = GeminiLLMService(api_key=gemini_key, model="gemini-1.5-flash")

    elif SELECTED_LLM == "DEEPSEEK":
        deepseek_key = os.getenv("DEEPSEEK_API_KEY")
        if not deepseek_key:
            print("⚠️  DEEPSEEK_API_KEY non trovata nelle variabili d'ambiente.")
            deepseek_key = input("Inserisci la tua DeepSeek API Key: ").strip()
        llm = DeepSeekLLMService(api_key=deepseek_key, model="deepseek-chat")
    
    else:
        raise ValueError(f"LLM non supportato: {SELECTED_LLM}")

    # 4) TTS
    tts = None
    if SELECTED_TTS == "ELEVENLABS":
        eleven_key = os.getenv("ELEVEN_API_KEY")
        if not eleven_key:
            print("⚠️  ELEVEN_API_KEY non trovata nelle variabili d'ambiente.")
            eleven_key = input("Inserisci la tua ElevenLabs API Key: ").strip()
        tts = ElevenLabsTTSService(
            api_key=eleven_key,
            voice_id="sKbNSlHXq99bttvf8rRF",
            model_id="eleven_v3",
            language="it-IT",
        )

    elif SELECTED_TTS == "COQUI":
        # Richiede che 'mpv' sia installato nel sistema
        tts = CoquiXTTSService(
            language="it-IT",
            device="cpu",  # o "cuda" se disponibile
            default_speaker_wav="reference_audio.wav"
        )
    
    else:
        raise ValueError(f"TTS non supportato: {SELECTED_TTS}")

    # 5) Cervello
    brain = RobotBrain(
        robot_client=robot,
        recognizer=recognizer,
        llm_service=llm,
        tts_service=tts,
        default_mood=VoiceMood.NEUTRAL,
        # initial_state=None -> Default: ConfigurationState
    )

    # 6) Loop della state machine
    while True:
        brain.step()
        sleep(0.05)


if __name__ == "__main__":
    main()
