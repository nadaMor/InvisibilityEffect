import cv2

def make_invisible(frame, background, mask):

    # 1. invert the mask to get the non-red areas
    mask_inv = cv2.bitwise_not(mask)

    # 2. keep everything except the scarf from the original frame
    part1 = cv2.bitwise_and(frame, frame, mask=mask_inv)

    # 3. keep only the background where the scarf is located
    part2 = cv2.bitwise_and(background, background, mask=mask)

    # 4. combine both images
    result = cv2.add(part1, part2)

    return result 