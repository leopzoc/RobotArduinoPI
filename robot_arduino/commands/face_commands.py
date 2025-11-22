# robot_arduino/commands/face_commands.py
from __future__ import annotations

from robot_arduino.commands.base_command import Command


class SetHappyFaceCommand(Command):
    """Imposta la faccina felice :)"""

    def execute(self) -> None:
        self.client.set_face_happy()


class SetNeutralFaceCommand(Command):
    """Imposta la faccina neutra : |"""

    def execute(self) -> None:
        self.client.set_face_neutral()


class SetSadFaceCommand(Command):
    """Imposta la faccina triste :("""

    def execute(self) -> None:
        self.client.set_face_sad()
