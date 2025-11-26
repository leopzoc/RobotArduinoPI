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


class DoJoyGestureCommand(Command):
    """Movimento 'gioia'."""

    def execute(self) -> None:
        self.client.do_joy()


class DoStrongYesGestureCommand(Command):
    """Movimento 'sì' forte."""

    def execute(self) -> None:
        self.client.do_strong_yes()


class DoStrongNoGestureCommand(Command):
    """Movimento 'no' forte."""

    def execute(self) -> None:
        self.client.do_strong_no()


class CalibrateRightCommand(Command):
    """Calibrazione stepper +100."""

    def execute(self) -> None:
        self.client.calibrate_right()


class CalibrateLeftCommand(Command):
    """Calibrazione stepper -100."""

    def execute(self) -> None:
        self.client.calibrate_left()


class SetStepperCenterCommand(Command):
    """Imposta centro stepper."""

    def execute(self) -> None:
        self.client.set_stepper_center()


class UnsetStepperCenterCommand(Command):
    """Rimuove centro stepper."""

    def execute(self) -> None:
        self.client.unset_stepper_center()


