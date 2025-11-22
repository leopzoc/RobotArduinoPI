# robot_arduino/robot_brain.py
from __future__ import annotations

from typing import Optional, Any

from robot_arduino.model.enums import BrainState as TypeOfState, VoiceMood
from robot_arduino.robot_client import RobotClient
from robot_arduino.services.stt_strategy.recognizer_service import RecognizerService
from robot_arduino.services.llm.llm_service import LLMService
from robot_arduino.services.tts_strategy.tts_service import TTSService

from robot_arduino.states.base_state import BrainState
from robot_arduino.states.idle_state import IdleState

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
)

# --- FACE COMMAND ---
from robot_arduino.commands.face_commands import (
    SetHappyFaceCommand,
    SetNeutralFaceCommand,
    SetSadFaceCommand,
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
            initial_state = IdleState()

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
        return self.recognizer.listen(timeout=timeout)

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
        #       1) FACCIA IN BASE AL MOOD
        # ------------------------------------------------------------
        if mood == VoiceMood.HAPPY:
            SetHappyFaceCommand(self.robot_client).execute()
        elif mood == VoiceMood.SAD:
            SetSadFaceCommand(self.robot_client).execute()
        else:
            SetNeutralFaceCommand(self.robot_client).execute()

        # ------------------------------------------------------------
        #       2) GESTURE IN BASE AL PAYLOAD
        # ------------------------------------------------------------
        gesture = reply_payload.get("gesture")

        if gesture == "YES":
            DoYesGestureCommand(self.robot_client).execute()
        elif gesture == "NO":
            DoNoGestureCommand(self.robot_client).execute()
        elif gesture == "SAD":
            DoSadGestureCommand(self.robot_client).execute()

        # ------------------------------------------------------------
        #       3) TTS: PARLARE
        # ------------------------------------------------------------
        if text:
            self.tts_service.speak(text, mood)

        # ------------------------------------------------------------
        #       4) TORNARE IN STANDBY (LED RING)
        # ------------------------------------------------------------
        SetStandbyModeCommand(self.robot_client).execute()
