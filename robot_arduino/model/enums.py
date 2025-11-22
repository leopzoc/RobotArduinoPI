# robot_arduino/model/enums.py

from enum import Enum, auto


class RobotMode(Enum):
    STANDBY = "S"
    LISTEN  = "L"
    PROCESS = "E"
    TALK    = "T"


class BrainState(Enum):
    IDLE       = auto()
    LISTENING  = auto()
    THINKING = auto()
    SPEAKING   = auto()
    ERROR = auto()


class VoiceMood(Enum):
    NEUTRAL = auto()
    HAPPY   = auto()
    SAD     = auto()
    ANGRY   = auto()   # aggiunta


    # se vuoi: CONFUSED, ANGRY, ecc.
