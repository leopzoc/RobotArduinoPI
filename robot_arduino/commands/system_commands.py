# robot_arduino/commands/system_commands.py
from __future__ import annotations

from robot_arduino.commands.base_command import Command


class RebootArduinoCommand(Command):
    """Riavvia Arduino (Soft Reset)."""

    def execute(self) -> None:
        self.client.reboot_arduino()
