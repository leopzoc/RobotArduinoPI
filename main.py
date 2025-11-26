# main.py
from time import sleep
import os

from robot_arduino.robot_client import RobotClient
from robot_arduino.robot_brain import RobotBrain
from robot_arduino.model.enums import VoiceMood

from robot_arduino.services.stt_strategy.google_recognizer_service import GoogleRecognizerService
from robot_arduino.services.llm.gemini_llm_service import GeminiLLMService
from robot_arduino.services.tts_strategy.elevenlabs_tts_service import ElevenLabsTTSService


def main() -> None:
    print("=== Avvio robot ===")

    # 1) Arduino
    robot = RobotClient(port="COM5")  # cambia la porta se serve
    robot.connect()

    # 2) STT
    recognizer = GoogleRecognizerService(language="it-IT")

    # 3) LLM (Gemini)
    # Puoi impostare GEMINI_API_KEY nelle variabili d'ambiente o inserirla qui
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        # Fallback: chiedi all'utente o usa una stringa vuota (che causerà errore se non settata)
        print("⚠️  GEMINI_API_KEY non trovata nelle variabili d'ambiente.")
        gemini_key = input("Inserisci la tua Gemini API Key: ").strip()

    llm = GeminiLLMService(
        api_key=gemini_key,
        model="gemini-1.5-flash",
    )

    # 4) TTS (ElevenLabs)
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
