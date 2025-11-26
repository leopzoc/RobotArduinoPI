# robot_arduino/commands/mode_commands.py
from __future__ import annotations

from robot_arduino.commands.base_command import Command


class SetStandbyModeCommand(Command):
    """Imposta il mode STANDBY (LED ring)."""

    def execute(self) -> None:
        self.client.set_standby()


class SetListenModeCommand(Command):
    """Imposta il mode LISTEN (LED ring)."""

    def execute(self) -> None:
        self.client.set_listen()


class SetProcessModeCommand(Command):
    """Imposta il mode PROCESS (LED ring)."""

    def execute(self) -> None:
        self.client.set_process()


class SetTalkModeCommand(Command):
    """Imposta il mode TALK (LED ring)."""

    def execute(self) -> None:
        self.client.set_talk()


class SetErrorModeCommand(Command):
    """Imposta il mode ERROR (lampeggio rosso)."""

    def execute(self) -> None:
        self.client.set_error_mode()


class SetTurnoffModeCommand(Command):
    """Spegne i LED (Turnoff)."""

    def execute(self) -> None:
        self.client.set_turnoff_mode()


class TurnRingOffCommand(Command):
    """Spegne completamente il Ring."""

    def execute(self) -> None:
        self.client.turn_ring_off()


class TurnRingOnCommand(Command):
    """Accende il Ring."""

    def execute(self) -> None:
        self.client.turn_ring_on()
