# robot_arduino/states/thinking_state.py
from __future__ import annotations

from robot_arduino.states.base_state import BrainState
from robot_arduino.model.enums import BrainState as TypeOfState
from robot_arduino.states.speaking_state import SpeakingState
from robot_arduino.states.idle_state import IdleState


class ThinkingState(BrainState):
    """
    Stato in cui il robot elabora la risposta con l'LLM.
    """

    def __init__(self, user_text: str) -> None:
        self.user_text = user_text

    def on_enter(self) -> None:
        self.context.set_logical_state(TypeOfState.THINKING)
        # Command animazione "processing"
        from robot_arduino.commands.mode_commands import SetProcessModeCommand
        SetProcessModeCommand(self.context.robot_client).execute()

    def handle(self) -> None:
        reply_payload = self.context.think(self.user_text)

        if reply_payload is None:
            self.context.transition_to(IdleState())
            return

        self.context.transition_to(SpeakingState(reply_payload))
