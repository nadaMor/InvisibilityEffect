import cv2
from color_detection import detect_red_cloak

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    raise RuntimeError("Cannot access webcam")

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        mask = detect_red_cloak(frame)

        cv2.imshow("Original camera", frame)
        cv2.imshow("Red detection mask", mask)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
finally:
    cap.release()
    cv2.destroyAllWindows()