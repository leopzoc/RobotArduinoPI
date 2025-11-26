import time
from robot_arduino.robot_client import RobotClient
from robot_arduino.model.enums import RobotMode

def main():
    print("--- Robot Test Script ---")
    # Change COM port if necessary
    robot = RobotClient(port="/dev/ttyACM0") 
    
    try:
        print("Connecting...")
        robot.connect()
        
        print("\n--- Testing Modes (LED Ring) ---")
        modes = [
            (RobotMode.STANDBY, "Standby (Breathing Cyan)"),
            (RobotMode.LISTEN, "Listen (Rotating Green)"),
            (RobotMode.PROCESS, "Process (Rainbow)"),
            (RobotMode.TALK, "Talk (Pulsing Purple)")
        ]
        
        for mode, desc in modes:
            print(f"Setting mode: {desc}")
            robot.set_mode(mode)
            time.sleep(3)

        print("\n--- Testing Faces (Matrix) ---")
        print("Happy")
        robot.set_face_happy()
        time.sleep(2)
        
        print("Neutral")
        robot.set_face_neutral()
        time.sleep(2)
        
        print("Sad")
        robot.set_face_sad()
        time.sleep(2)
        
        print("Angry")
        robot.set_face_angry()
        time.sleep(2)
        
        print("Love")
        robot.set_face_love()
        time.sleep(2)
        
        print("Surprise")
        robot.set_face_surprise()
        time.sleep(2)

        print("\n--- Testing Gestures (Servos) ---")
        print("Yes")
        robot.do_yes()
        time.sleep(1)
        
        print("No")
        robot.do_no()
        time.sleep(1)
        
        print("Sad Gesture")
        robot.do_sad()
        time.sleep(2)

        print("Sad Joy")
        robot._send_char('J')
        time.sleep(2)

        print("\nTest Complete. Returning to Standby.")
        robot.set_standby()
        robot.set_face_neutral()

    except Exception as e:
        print(f"Error: {e}")
    finally:
        robot.close()

if __name__ == "__main__":
    main()
