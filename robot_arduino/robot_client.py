
import serial
import time
from typing import Optional
from robot_arduino.model.enums import RobotMode


RESET_DELAY_S = 2.0  # attesa dopo apertura seriale



class RobotClient:
    """
    Facade per il robot Arduino:
    - gestisce la seriale
    - espone metodi ad alto livello per cambiare stato e fare gesture.
    """

    def __init__(self, port: str = "COM5", baudrate: int = 115200):
        self.port = port
        self.baudrate = baudrate
        self.ser: serial.Serial | None = None

    # ----------------- Gestione connessione -----------------

    def connect(self):
        """
        Apre la porta seriale e gestisce il piccolo delay di reset di Arduino.
        """
        try:
            self.ser = serial.Serial(self.port, baudrate=self.baudrate, timeout=0)
        except serial.SerialException as e:
            raise RuntimeError(f"Impossibile aprire la porta {self.port}: {e}")

        time.sleep(RESET_DELAY_S)
        self.ser.reset_input_buffer()
        print(f"[RobotClient] Connesso su {self.ser.port}")

    def close(self):
        """
        Chiude la porta seriale, se aperta.
        """
        if self.ser and self.ser.is_open:
            self.ser.close()
            print("[RobotClient] Seriale chiusa")

    # ----------------- Metodi di base -----------------

    def _send_char(self, c: str):
        """
        Invia UN solo carattere ASCII ad Arduino.
        """
        if not self.ser or not self.ser.is_open:
            raise RuntimeError("Seriale non aperta: chiama connect() prima.")

        if len(c) != 1:
            raise ValueError("Devo inviare un solo carattere alla volta.")
        self.ser.write(c.encode("ascii"))
        self.ser.flush()
        # print(f"[RobotClient] Inviato: {c}")  # se vuoi debug

    # ----------------- Modalità continue (LED ring) -----------------

    def set_mode(self, mode: RobotMode):
        """
        Cambia la modalità principale del robot (LED ring / stato globale).
        """
        self._send_char(mode.value)

    def setChar(self, c: str):
        self._send_char(c)

    def set_standby(self):
        self.set_mode(RobotMode.STANDBY)

    def set_listen(self):
        self.set_mode(RobotMode.LISTEN)

    def set_process(self):
        self.set_mode(RobotMode.PROCESS)

    def set_talk(self):
        self.set_mode(RobotMode.TALK)

    # ----------------- Faccine (matrice 8x8) -----------------

    def set_face_happy(self):
        """Faccina :)"""
        self._send_char("H")

    def set_face_neutral(self):
        """Faccina |"""
        self._send_char("F")

    def set_face_sad(self):
        """:("""
        self._send_char("B")

    def set_face_angry(self):
        """>:("""
        self._send_char("A")

    def set_face_love(self):
        """<3"""
        self._send_char("V")

    def set_face_surprise(self):
        """:O"""
        self._send_char("O")

    # ----------------- Gesture (servo/stepper) -----------------

    def do_yes(self):
        """Movimento 'sì' con la testa."""
        self._send_char("Y")

    def do_no(self):
        """Movimento 'no'."""
        self._send_char("N")

    def do_sad(self):
        """Movimento 'deluso' (guarda in su + no)."""
        self._send_char("D")

    def do_joy(self):
        """Movimento felice (guarda in alto e basso + si + no)."""
        self._send_char("J")

if __name__ == "__main__":
    leo = RobotClient()
    leo.connect()
    leo.set_face_angry()
    leo.do_joy()

