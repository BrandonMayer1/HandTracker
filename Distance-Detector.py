import cv2
import mediapipe as mp
import math
import serial

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
arduino = serial.Serial(port='COM3', baudrate=9600, timeout=.1)

##Change later for calibration
def determineDistance(pixelDistance):
    return (900*19.3)/pixelDistance

def moveServo(angle_x, angle_y):
    command = f"{angle_x},{angle_y}\n".encode()  
    arduino.write(command)

def imageCapture(capture):
    with mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.5) as hands:
        while True:
            ret, frame = capture.read()
            if not ret:
                break


            frame_height, frame_width, _ = frame.shape

            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(image)

            # Draw landmarks
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                    ##Finds the pixel distance between top of middle to wrist
                    wrist = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST]
                    middle_finger_tip = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]

                    wrist_x, wrist_y = int(wrist.x * frame_width), int(wrist.y * frame_height)
                    tip_x, tip_y = int(middle_finger_tip.x * frame_width), int(middle_finger_tip.y * frame_height)

                    # Calculate Euclidean distance
                    dist = math.hypot(tip_x - wrist_x, tip_y - wrist_y)
                    cv2.circle(frame, (wrist_x, wrist_y), 8, (0, 255, 0), -1)
                    cv2.circle(frame, (tip_x, tip_y), 8, (0, 0, 255), -1)
                    ##Uses average hand size and focal point to calculate how far from the camera
                    realWorldDist = determineDistance(dist)
                    centerHand = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_MCP]

                    centerHand_x_pixel = centerHand.x * frame_width
                    frame_center_x = frame_width / 2

                    centerHand_y_pixel = centerHand.y * frame_height
                    frame_center_y = frame_height / 2

                    offset_y = centerHand_y_pixel - frame_center_y
                    offset_x = centerHand_x_pixel -frame_center_x

                    moveServo(
                        int(90 - (offset_x / frame_center_x) * 30),  # pan (X)
                        int(90 - (offset_y / frame_center_y) * 30)   # tilt (Y)
                    )

                    # Put distance text on the frame
                    cv2.putText(frame, f"Dist: {int(realWorldDist)} cm", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                                1, (255, 255, 255), 2)

            cv2.imshow("Hand Detection", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    capture.release()
    cv2.destroyAllWindows()


def main():
    capture = cv2.VideoCapture(0)
    imageCapture(capture)


if __name__ == "__main__":
    main()  