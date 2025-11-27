# robot_arduino/states/speaking_state.py
from __future__ import annotations

from typing import Any

from robot_arduino.states.base_state import BrainState
from robot_arduino.model.enums import BrainState as BrainStateEnum
from robot_arduino.states.error_state import ErrorState


class SpeakingState(BrainState):
    """
    Stato in cui il robot esegue gesti + TTS.
    """

    def __init__(self, reply_payload: dict[str, Any]) -> None:
        self.reply_payload = reply_payload

    def on_enter(self) -> None:
        self.context.set_logical_state(BrainStateEnum.SPEAKING)
        # Command "sto parlando" rimosso da qui: sarà attivato dal callback del TTS
        # quando l'audio parte effettivamente.
        # from robot_arduino.commands.mode_commands import SetTalkModeCommand
        # SetTalkModeCommand(self.context.robot_client).execute()

    def handle(self) -> None:
        try:
            self.context.speak(self.reply_payload)
        except Exception as exc:
            # se qualcosa va storto → ErrorState
            self.context.transition_to(ErrorState(error=exc))
            return

        # se tutto ok → torniamo in Idle
        from robot_arduino.states.idle_state import IdleState
        self.context.transition_to(IdleState())
