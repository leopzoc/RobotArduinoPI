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
