import cv2
import numpy as np

def detect_red_cloak(frame):

    # 1. convert the image from BGR to HSV
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # 2. define the lower and upper red color ranges
    lower_red1 = np.array([0, 120, 70])
    upper_red1 = np.array([10, 255, 255])

    lower_red2 = np.array([170, 120, 70])
    upper_red2 = np.array([180, 255, 255]) 

    # 3. detect red pixels using cv2.inRange()
    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)

    # 4. combine the two masks 
    mask = cv2.bitwise_or(mask1, mask2)

    # create a 5x5 elliptical kernel
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

    # remove small white noise using morphological opening
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    # fill small black holes using morphological closing
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    return mask 