# main.py
from time import sleep
import os
import sys
import signal

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from robot_arduino.robot_client import RobotClient
from robot_arduino.robot_brain import RobotBrain
from robot_arduino.model.enums import VoiceMood

from robot_arduino.services.stt_strategy.google_recognizer_service import GoogleRecognizerService
from robot_arduino.services.llm.deepseek_llm_service import DeepSeekLLMService
from robot_arduino.services.llm.gemini_llm_service import GeminiLLMService
from robot_arduino.services.tts_strategy.coqui_xtts_service import CoquiXTTSService
from robot_arduino.services.tts_strategy.elevenlabs_tts_service import ElevenLabsTTSService

def _select_stt():
    print("\n--- SELEZIONE STT ---")
    print("1. Google Speech Recognition (Cloud, Default)")
    print("2. Whisper (Locale, faster-whisper)")
    
    choice = input("Scegli un STT (1-2): ").strip()
    
    if choice == "2":
        print(">> Hai scelto Whisper (Locale).")
        from robot_arduino.services.stt_strategy.whisper_recognizer_service import WhisperRecognizerService
        # Tuning parametri VAD per evitare "tagli"
        return WhisperRecognizerService(
            language="it", 
            model_size="tiny", 
            device="cpu", # Force CPU to avoid cuDNN errors
            pause_threshold=1.5, # Più tollerante alle pause
            energy_threshold=300
        )
    else:
        print(">> Hai scelto Google (Cloud).")
        return GoogleRecognizerService(language="it-IT")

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
    print("5. ChatTTS (Sperimentale, Locale)")
    print("6. Piper TTS (Veloce, Locale)")
    print("7. ChatterBox TTS (Emozioni, Python 3.11)")
    
    choice = input("Scegli un TTS (1-7): ").strip()
    
    if choice == "1":
        print(">> Hai scelto Coqui XTTS.")
        return CoquiXTTSService(
            language="it-IT",
            device="cuda",  # Whisper is on CPU, so we can use GPU for TTS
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

    elif choice == "5":
        print(">> Hai scelto ChatTTS (Sperimentale).")
        from robot_arduino.services.tts_strategy.chat_tts_service import ChatTTSService
        return ChatTTSService(language="it-IT")

    elif choice == "6":
        print(">> Hai scelto Piper TTS (Veloce, Locale).")
        from robot_arduino.services.tts_strategy.piper_tts_service import PiperTTSService
        return PiperTTSService()

    elif choice == "7":
        print(">> Hai scelto ChatterBox TTS (Emozioni, Python 3.11).")
        from robot_arduino.services.tts_strategy.chatterbox_service import ChatterBoxTTSService
        return ChatterBoxTTSService(device="cuda")
        
    else:
        print("Scelta non valida, uso Coqui XTTS di default.")
        return CoquiXTTSService(language="it-IT")

def main() -> None:
    print("=== Avvio robot ===")

    # 1) Arduino
    # Nota: Assicurati che la porta sia corretta (es. /dev/ttyACM0 o /dev/ttyACM1)
    robot = RobotClient(port="/dev/ttyACM0") 
    try:
        robot.connect()
    except Exception as e:
        print(f"Attenzione: Impossibile connettersi ad Arduino: {e}")
        # Proseguiamo comunque per testare il resto, ma il robot non si muoverà

    # 2) STT
    recognizer = _select_stt()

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
    print("Robot avviato. Premi Ctrl+C o Ctrl+Z per terminare.")
    
    def shutdown_handler(sig, frame):
        print("\n[Main] Ricevuto segnale di arresto. Chiusura in corso...")
        raise KeyboardInterrupt

    signal.signal(signal.SIGINT, shutdown_handler)
    signal.signal(signal.SIGTSTP, shutdown_handler) # Ctrl+Z

    try:
        while True:
            brain.step()
            sleep(0.05)
    except KeyboardInterrupt:
        print("[Main] Interruzione manuale rilevata.")
    finally:
        print("[Main] Esecuzione cleanup...")
        if 'tts' in locals() and hasattr(tts, 'cleanup'):
            tts.cleanup()
        print("[Main] Chiusura completata. Bye!")

if __name__ == "__main__":
    main()
