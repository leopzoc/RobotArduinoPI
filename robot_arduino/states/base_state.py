# robot_arduino/states/base_state.py
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING
#Evita gli import circolari
if TYPE_CHECKING:
    from robot_arduino.robot_brain import RobotBrain


class BrainState(ABC):
    """
    Base per tutti gli stati del cervello.
    """

    _context: RobotBrain

    @property
    def context(self) -> RobotBrain:
        return self._context

    @context.setter
    def context(self, context: RobotBrain) -> None:
        self._context = context

    def on_enter(self) -> None:
        """Chiamato dopo una transition_to()."""
        pass

    @abstractmethod
    def handle(self) -> None:
        """Chiamato ad ogni `RobotBrain.step()`."""
        pass
