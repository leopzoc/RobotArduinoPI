# robot_arduino/robot_brain.py
from __future__ import annotations

import time
from typing import Optional, Any

from robot_arduino.model.enums import BrainState as TypeOfState, VoiceMood
from robot_arduino.robot_client import RobotClient
from robot_arduino.services.stt_strategy.recognizer_service import RecognizerService
from robot_arduino.services.llm.llm_service import LLMService
from robot_arduino.services.tts_strategy.tts_service import TTSService

from robot_arduino.states.base_state import BrainState
from robot_arduino.states.idle_state import IdleState
from robot_arduino.states.configuration_State import ConfigurationState

# --- MODE COMMAND (LED ring) ---
from robot_arduino.commands.mode_commands import (
    SetStandbyModeCommand,
    SetListenModeCommand,
    SetProcessModeCommand,
    SetTalkModeCommand,
)

# --- GESTURE COMMAND ---
from robot_arduino.commands.gesture_commands import (
    DoYesGestureCommand,
    DoNoGestureCommand,
    DoSadGestureCommand,
    DoJoyGestureCommand,
    DoStrongYesGestureCommand,
    DoStrongNoGestureCommand,
)

# --- FACE COMMAND ---
from robot_arduino.commands.face_commands import (
    SetHappyFaceCommand,
    SetNeutralFaceCommand,
    SetSadFaceCommand,
    SetAngryFaceCommand,
    SetLoveFaceCommand,
    SetSurpriseFaceCommand,
)


class RobotBrain:
    """
    CONTEXT del pattern State.

    Gli STATE gestiscono il flusso:
        Idle → Listening → Thinking → Speaking

    RobotBrain implementa la logica concreta:
        - listen()  → STT
        - think()   → LLM
        - speak()   → faccia + gesture + TTS
    """

    def __init__(
        self,
        robot_client: RobotClient,
        recognizer: RecognizerService,
        llm_service: LLMService,
        tts_service: TTSService,
        default_mood: VoiceMood = VoiceMood.NEUTRAL,
        initial_state: BrainState | None = None,
    ) -> None:

        self._state = None
        self.robot_client = robot_client
        self.recognizer = recognizer
        self.llm_service = llm_service
        self.tts_service = tts_service
        self.default_mood = default_mood

        # Stato logico per debug/UI
        self.logical_state: TypeOfState = TypeOfState.IDLE

        if initial_state is None:
            initial_state = ConfigurationState()

        self.transition_to(initial_state)

    # ------------------------------------------------------------
    #       STATE MACHINE: TRANSIZIONE DI STATO
    # ------------------------------------------------------------
    def transition_to(self, state: BrainState) -> None:
        """
        Cambia stato e chiama on_enter() del nuovo stato.
        """
        self._state = state
        state.context = self
        state.on_enter()

    def step(self) -> None:
        """Esegue un passo della State Machine."""
        self._state.handle()

    # ------------------------------------------------------------
    #                   API USATA DAGLI STATI
    # ------------------------------------------------------------

    def set_logical_state(self, new_state: TypeOfState) -> None:
        self.logical_state = new_state

    def listen(self, timeout: float | None = None) -> Optional[str]:
        """
        ListeningState chiama questo metodo per usare il servizio STT.
        """
        # Il timeout passato da IdleState (es. 3.0) viene ignorato se il servizio
        # non lo supporta nel metodo listen_and_recognize.
        # Per ora usiamo il default del servizio.
        return self.recognizer.listen_and_recognize(timeout=timeout)

    def think(self, user_text: str) -> Optional[dict[str, Any]]:
        """
        ThinkingState chiama questo metodo per ottenere una risposta dall'LLM.
        """
        return self.llm_service.generate_reply(user_text)

    def speak(self, reply_payload: dict[str, Any]) -> None:
        """
        Called ONLY by SpeakingState.

        Controlla:
        - faccia del robot
        - gesture fisiche
        - voce (TTS)
        - ripristino STANDBY
        """

        # --- testo ---
        print(f"[RobotBrain] SPEAK PAYLOAD: {reply_payload}")
        text = reply_payload.get("text", "") or ""

        # --- mood (stringa o enum) ---
        mood_value = reply_payload.get("mood", self.default_mood)
        if isinstance(mood_value, str):
            try:
                mood = VoiceMood[mood_value.upper()]
            except KeyError:
                mood = self.default_mood
        else:
            mood = mood_value

        # ------------------------------------------------------------
        #       1) FACCIA IN BASE AL CAMPO 'face'
        # ------------------------------------------------------------
        face_str = reply_payload.get("face", "NEUTRAL")
        if face_str == "HAPPY":
            SetHappyFaceCommand(self.robot_client).execute()
        elif face_str == "SAD":
            SetSadFaceCommand(self.robot_client).execute()
        elif face_str == "ANGRY":
            SetAngryFaceCommand(self.robot_client).execute()
        elif face_str == "SURPRISE":
            SetSurpriseFaceCommand(self.robot_client).execute()
        elif face_str == "LOVE":
            SetLoveFaceCommand(self.robot_client).execute()
        else:
            SetNeutralFaceCommand(self.robot_client).execute()

        # ------------------------------------------------------------
        #       2) TTS: PARLARE (AVVIARE VOCE)
        # ------------------------------------------------------------
        if text:
            # Callback per attivare i LED "Talking" solo quando parte l'audio
            def on_audio_start():
                print("[RobotBrain] Audio starting -> LED Talking Mode")
                SetTalkModeCommand(self.robot_client).execute()

            self.tts_service.speak(text, mood, on_start_audio=on_audio_start)
            
            # Pausa richiesta dall'utente prima della gesture
            time.sleep(0.5)

        # ------------------------------------------------------------
        #       3) GESTURE IN BASE AL PAYLOAD (DOPO IL TTS)
        # ------------------------------------------------------------
        gesture = reply_payload.get("gesture")

        if gesture == "YES":
            DoYesGestureCommand(self.robot_client).execute()
        elif gesture == "NO":
            DoNoGestureCommand(self.robot_client).execute()
        elif gesture == "SAD":
            DoSadGestureCommand(self.robot_client).execute()
        elif gesture == "JOY":
            DoJoyGestureCommand(self.robot_client).execute()
        elif gesture == "STRONG_YES":
            DoStrongYesGestureCommand(self.robot_client).execute()
        elif gesture == "STRONG_NO":
            DoStrongNoGestureCommand(self.robot_client).execute()

        # ------------------------------------------------------------
        #       4) TORNARE IN STANDBY (LED RING)
        # ------------------------------------------------------------
        # Questo viene fatto da IdleState.on_enter(), quindi qui potremmo rimuoverlo
        # o lasciarlo per sicurezza. Lo rimuoviamo per evitare doppio comando.
        # SetStandbyModeCommand(self.robot_client).execute()
