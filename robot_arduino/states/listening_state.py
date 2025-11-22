# robot_arduino/states/listening_state.py
from __future__ import annotations

from robot_arduino.states.base_state import BrainState
from robot_arduino.model.enums import BrainState as TypeOfState
from robot_arduino.states.thinking_state import ThinkingState
from robot_arduino.states.idle_state import IdleState


class ListeningState(BrainState):
    """
    Stato di ascolto: il robot ascolta l'utente.
    """

    def on_enter(self) -> None:
        self.context.set_logical_state(TypeOfState.LISTENING)
        # Command animazione "sto ascoltando"

    def handle(self) -> None:
        user_text = self.context.listen(timeout=5.0)

        if user_text is None or user_text.strip() == "":
            self.context.transition_to(IdleState())
            return

        self.context.transition_to(ThinkingState(user_text))
