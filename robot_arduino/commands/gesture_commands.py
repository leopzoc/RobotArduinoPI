# robot_arduino/commands/gesture_commands.py
from __future__ import annotations

from robot_arduino.commands.base_command import Command


class DoYesGestureCommand(Command):
    """Movimento 'sì' con la testa."""

    def execute(self) -> None:
        self.client.do_yes()


class DoNoGestureCommand(Command):
    """Movimento 'no' con la testa."""

    def execute(self) -> None:
        self.client.do_no()


class DoSadGestureCommand(Command):
    """Movimento 'deluso' (guarda in basso + no)."""

    def execute(self) -> None:
        self.client.do_sad()


