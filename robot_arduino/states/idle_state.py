# robot_arduino/states/idle_state.py
from __future__ import annotations
from robot_arduino.states.base_state import BrainState
from robot_arduino.model.enums import BrainState as TypeOfState
from robot_arduino.states.listening_state import ListeningState

from robot_arduino.commands.mode_commands import SetStandbyModeCommand
from robot_arduino.commands.face_commands import SetNeutralFaceCommand


WAKE_WORDS = ["ciao robot", "hey robot", "ok robot", "robot"]


class IdleState(BrainState):
    """
    Stato di idle: il robot è in attesa della Wake Word.
    """

    def on_enter(self) -> None:
        self.context.set_logical_state(TypeOfState.IDLE)

        # LED / faccia per IDLE
        SetStandbyModeCommand(self.context.robot_client).execute()
        SetNeutralFaceCommand(self.context.robot_client).execute()

    def handle(self) -> None:
        """
        In IDLE ascoltiamo *solo* la wake word.

        Appena rilevata → ListeningState
        """
        text = self.context.listen(timeout=3.0)

        if not text:
            return  # rimani in Idle

        normalized = text.lower().strip()

        # verifica presenza wake word
        for ww in WAKE_WORDS:
            if ww in normalized:
                # Wake word trovata → listening
                self.context.transition_to(ListeningState())
                return

        # Nessuna wake word → rimani in Idle
        # NON si esce dallo stato
