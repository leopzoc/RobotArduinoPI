# robot_arduino/states/error_state.py
from __future__ import annotations

from robot_arduino.states.base_state import BrainState
from robot_arduino.model.enums import BrainState as TypeOfState


class ErrorState(BrainState):
    """
    Stato di errore.
    """

    def __init__(self, error: Exception | None = None) -> None:
        self.error = error

    def on_enter(self) -> None:
        self.context.set_logical_state(TypeOfState.ERROR)
        # Log error, LED rosso, ecc.
        # print(f"RobotBrain in ErrorState: {self.error!r}")

    def handle(self) -> None:
        # Dopo un passo, torniamo in Idle (comportamento semplice)
        from robot_arduino.states.idle_state import IdleState
        self.context.transition_to(IdleState())
