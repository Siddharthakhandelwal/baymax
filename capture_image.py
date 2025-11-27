import subprocess
import time
from picamera2 import Picamera2
import os

# Initialize the camera
picam2 = Picamera2()
picam2.configure(picam2.create_still_configuration())

# Start and capture image
picam2.start()
time.sleep(2)  # Give some time for the camera to adjust
image_path = "captured.jpg"
picam2.capture_file(image_path)
picam2.stop()

print(f"Image saved at {image_path}")

# Display the image using Xming GUI
subprocess.run(["xdg-open", image_path])

# Alternative method (if xdg-open does not work, use feh)
# subprocess.run(["feh", image_path])
