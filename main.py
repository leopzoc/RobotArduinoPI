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


    # --- MENU INTERATTIVO ---
    llm = _select_llm()
    tts = _select_tts()
    # ------------------------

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


def _select_llm():
    print("\n--- SELEZIONE LLM ---")
    print("1. DeepSeek")
    print("2. Gemini")
    print("3. OpenAI")
    
    choice = input("Scegli un modello (1-3): ").strip()
    
    if choice == "1":
        print(">> Hai scelto DeepSeek.")
        #key = input("Inserisci DeepSeek API Key: ").strip()
        key = "sk-b3187ac251ee44fb979a15f8faea3377"
        return DeepSeekLLMService(api_key=key, model="deepseek-chat")
        
    elif choice == "2":
        print(">> Hai scelto Gemini.")
        #key = input("Inserisci Gemini API Key: ").strip()
        key = "AIzaSyDQXFA9UPsDIXZU53JqPVsE21xbu2au1to"
        return GeminiLLMService(api_key=key, model="gemini-2.0-flash")
        
    elif choice == "3":
        print(">> Hai scelto OpenAI.")
        from robot_arduino.services.llm.openai_llm_service import OpenAILLMService
        key = input("Inserisci OpenAI API Key: ").strip()
        return OpenAILLMService(api_key=key, model="gpt-3.5-turbo")
        
    else:
        print("Scelta non valida, uso DeepSeek di default (senza chiave potrebbe fallire).")
        return DeepSeekLLMService(api_key="", model="deepseek-chat")


def _select_tts():
    print("\n--- SELEZIONE TTS ---")
    print("1. Coqui XTTS (Locale, GPU/CPU)")
    print("2. ElevenLabs (Cloud, API Key)")
    print("3. Azure TTS (Cloud, Key + Region)")
    print("4. Locale (pyttsx3, Robotico)")
    
    choice = input("Scegli un TTS (1-4): ").strip()
    
    if choice == "1":
        print(">> Hai scelto Coqui XTTS.")
        return CoquiXTTSService(
            language="it-IT",
            device="cuda",  # Prova cuda, mal che vada va in cpu
        )
        
    elif choice == "2":
        print(">> Hai scelto ElevenLabs.")
        key = input("Inserisci ElevenLabs API Key: ").strip()
        return ElevenLabsTTSService(
            api_key=key,
            voice_id="sKbNSlHXq99bttvf8rRF",
            model_id="eleven_v3",
            language="it-IT",
        )
        
    elif choice == "3":
        print(">> Hai scelto Azure TTS.")
        key = input("Inserisci Azure Subscription Key: ").strip()
        region = input("Inserisci Azure Region (es. westeurope): ").strip()
        from robot_arduino.services.tts_strategy.azure_tts_service import AzureTTSService
        return AzureTTSService(
            subscription_key=key,
            region=region,
            language="it-IT",
            voice_name="it-IT-ElsaNeural"
        )
        
    elif choice == "4":
        print(">> Hai scelto TTS Locale (pyttsx3).")
        from robot_arduino.services.tts_strategy.local_tts_service import LocalTTSService
        return LocalTTSService(language="it-IT")
        
    else:
        print("Scelta non valida, uso Coqui XTTS di default.")
        return CoquiXTTSService(language="it-IT")


if __name__ == "__main__":
    main()
