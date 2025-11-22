from __future__ import annotations
from abc import ABC, abstractmethod

from robot_arduino.robot_client import RobotClient


class Command(ABC):

    def __init__(self, client: RobotClient) -> None:
        self.client = client


    @abstractmethod
    def execute(self) -> None:
        pass

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}>"

