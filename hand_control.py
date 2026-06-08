import cv2
import mediapipe as mp

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

while True:
    success, frame = cap.read()

    if not success:
        break

    frame = cv2.flip(frame, 1)

    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    # Draw center lines
    cv2.line(frame, (w // 2, 0), (w // 2, h), (255, 255, 255), 2)
    cv2.line(frame, (0, h // 2), (w, h // 2), (255, 255, 255), 2)

    direction = "CENTER"

    if results.multi_hand_landmarks:
        for hand in results.multi_hand_landmarks:

            mp_draw.draw_landmarks(
                frame,
                hand,
                mp_hands.HAND_CONNECTIONS
            )

            tip = hand.landmark[9]

            x = int(tip.x * w)
            y = int(tip.y * h)

            cv2.circle(frame, (x, y), 12, (0, 255, 0), -1)

            center_x = w // 2
            center_y = h // 2

            dx = x - center_x
            dy = y - center_y

            dead_zone = 80

            if abs(dx) < dead_zone and abs(dy) < dead_zone:
                direction = "CENTER"

            elif abs(dx) > abs(dy):
                if dx > 0:
                    direction = "RIGHT"
                    print("HAND:", direction)
                else:
                    direction = "LEFT"
                    print("HAND:", direction)

            else:
                if dy > 0:
                    direction = "DOWN"
                    print("HAND:", direction)
                else:
                    direction = "UP"
                    print("HAND:", direction)

            cv2.putText(
                frame,
                direction,
                (40, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.5,
                (0, 255, 0),
                3
            )

    cv2.circle(frame, (w // 2, h // 2), 8, (0, 0, 255), -1)

    cv2.imshow("Direction Test", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == 27:  # ESC
        break

cap.release()
cv2.destroyAllWindows()