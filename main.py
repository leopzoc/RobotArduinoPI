# main.py
from time import sleep

from robot_arduino.robot_client import RobotClient
from robot_arduino.robot_brain import RobotBrain
from robot_arduino.model.enums import VoiceMood

from robot_arduino.services.stt_strategy.google_recognizer_service import GoogleRecognizerService
from robot_arduino.services.llm.llm_service import LLMService
from robot_arduino.services.tts_strategy.elevenlabs_tts_service import ElevenLabsTTSService


def main() -> None:
    print("=== Avvio robot ===")

    # 1) Arduino
    robot = RobotClient(port="COM5")  # cambia la porta se serve
    robot.connect()

    # 2) STT
    recognizer = GoogleRecognizerService(language="it-IT")

    # 3) LLM (qui metti le tue impostazioni reali)
    llm = LLMService(
        api_key="LA_TUA_OPENAI_KEY",
        model="gpt-4o-mini",
    )

    # 4) TTS (ElevenLabs)
    tts = ElevenLabsTTSService(
        api_key="LA_TUA_ELEVEN_KEY",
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
    )

    # 6) Loop della state machine
    while True:
        brain.step()
        sleep(0.05)


if __name__ == "__main__":
    main()
