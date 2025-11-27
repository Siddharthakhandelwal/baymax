import time
import cv2
from picamera2 import Picamera2

# Initialize Picamera2
camera = Picamera2()
camera.configure(camera.create_video_configuration(main={"size": (640, 480)}))
camera.start()

# Load pre-trained HOG person detector
hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

# Main loop
while True:
    # Capture frame
    frame = camera.capture_array()
    
    # Detect people in the frame
    boxes, weights = hog.detectMultiScale(frame, winStride=(8, 8), padding=(8, 8), scale=1.05)

    if len(boxes) == 0:
        print("No person detected!")
    else:
        # Assuming the first detected person is the one we're tracking
        x, y, w, h = boxes[0]
        center_x = x + w // 2

        # Check if the center of the bounding box is in the left or right half of the frame
        if center_x < frame.shape[1] // 2:
            print("Person is on the left")
        else:
            print("Person is on the right")

    # Show the frame for debugging
    cv2.imshow("Frame", frame)

    # Break loop with the 'q' key
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Clean up
cv2.destroyAllWindows()
camera.stop()
