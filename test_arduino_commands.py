import time
from robot_arduino.robot_client import RobotClient

def main():
    print("--- Arduino Robot Test Script ---")
    # Default port is COM5 as per robot_client.py. Change if needed.
    client = RobotClient()
    
    try:
        print("Connecting to robot...")
        client.connect()
        print("Connected!")
    except Exception as e:
        print(f"Failed to connect: {e}")
        print("Check if the robot is plugged in and the port is correct (default COM5).")
        return

    # Helper to run a test
    def run_test(name, func, delay=2.0):
        print(f"Testing: {name}")
        func()
        time.sleep(delay)

    try:
        # Modes
        print("\n--- Testing Modes ---")
        run_test("Standby", client.set_standby)
        run_test("Listen", client.set_listen)
        run_test("Process", client.set_process)
        run_test("Talk", client.set_talk)

        # Faces
        print("\n--- Testing Faces ---")
        run_test("Happy", client.set_face_happy)
        run_test("Neutral", client.set_face_neutral)
        run_test("Sad", client.set_face_sad)
        run_test("Angry", client.set_face_angry)
        run_test("Love", client.set_face_love)
        run_test("Surprise", client.set_face_surprise)

        # Gestures
        print("\n--- Testing Gestures ---")
        # Gestures might take longer to physically execute
        run_test("Yes (Nod)", client.do_yes, delay=3.0) 
        run_test("No (Shake)", client.do_no, delay=3.0)
        run_test("Sad (Look Down)", client.do_sad, delay=4.0)
        run_test("joy (look happy)", client.do_joy, delay=4.0)


        print("\n--- Test Complete ---")
        # Return to neutral state
        client.set_standby()
        client.set_face_neutral()

    except KeyboardInterrupt:
        print("\nTest interrupted by user.")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
    finally:
        client.close()
        print("Connection closed.")

if __name__ == "__main__":

    while True:
        client = RobotClient()
        client.connect()
        a = str(input())

        dictROB = {
            "H" : 'H',
            "J": 'J',
            "S" : 'B'
        }
        client._send_char(dictROB.get(a))
