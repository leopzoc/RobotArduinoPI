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


class SetAngryFaceCommand(Command):
    """Imposta la faccina arrabbiata >:("""

    def execute(self) -> None:
        self.client.set_face_angry()


class SetLoveFaceCommand(Command):
    """Imposta la faccina innamorata <3"""

    def execute(self) -> None:
        self.client.set_face_love()


class SetSurpriseFaceCommand(Command):
    """Imposta la faccina sorpresa :O"""

    def execute(self) -> None:
        self.client.set_face_surprise()


class ToggleFaceDisplayCommand(Command):
    """Accende/Spegne il display."""

    def execute(self) -> None:
        self.client.toggle_face_display()
