import os
import time
from datetime import datetime

def capture_images(interval=5, total_images=10, save_dir="photos"):
    # Ensure the directory exists
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
    
    print(f"Saving images to: {save_dir}")
    
    for i in range(total_images):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{save_dir}/image_{timestamp}.jpg"
        
        # Capture image using libcamera-still
        os.system(f"libcamera-still -o {filename} --nopreview -t 1000")
        print(f"Captured: {filename}")
        
        time.sleep(interval)
    
    print("Image capture complete.")

if __name__ == "__main__":
    capture_images()
