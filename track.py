from picamera2 import Picamera2
import cv2
import numpy as np
import time

def initialize_camera():
    """Initialize Pi Camera"""
    picam2 = Picamera2()
    preview_config = picam2.create_preview_configuration()
    picam2.configure(preview_config)
    picam2.start()
    return picam2

def track_specific_human(template):
    """
    Track a specific human using template matching
    template: numpy array of the human image to track
    """
    # Initialize camera
    picam2 = initialize_camera()
    
    # Convert template to grayscale if it's not already
    if len(template.shape) == 3:
        template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
    else:
        template_gray = template
    
    # Get template dimensions
    h, w = template_gray.shape
    
    print("Starting template-based tracking...")
    
    try:
        while True:
            # Capture frame
            frame = picam2.capture_array()
            frame_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Apply template matching
            result = cv2.matchTemplate(frame_gray, template_gray, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            # If the match is good enough (adjust threshold as needed)
            if max_val > 0.6:
                # Get the coordinates
                top_left = max_loc
                bottom_right = (top_left[0] + w, top_left[1] + h)
                
                # Draw rectangle around the match
                cv2.rectangle(frame, top_left, bottom_right, (0, 255, 0), 2)
                
                # Calculate and draw center point
                center_x = top_left[0] + w//2
                center_y = top_left[1] + h//2
                cv2.circle(frame, (center_x, center_y), 4, (0, 255, 0), -1)
                
                # Add confidence score
                confidence = f"Confidence: {max_val:.2f}"
                cv2.putText(frame, confidence, (top_left[0], top_left[1] - 10),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                
                print(f"Template matched at position: ({center_x}, {center_y}) with confidence: {max_val:.2f}")
            else:
                cv2.putText(frame, "Target Lost", (100, 50),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
                print("Target lost - confidence too low")
            
            # Display the frame
            cv2.imshow('Template Tracking', frame)
            
            # Break loop with 'q' key
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        print("Stopping tracking...")
    
    finally:
        cv2.destroyAllWindows()
        picam2.stop()

# Example usage:
if __name__ == "__main__":
    # Load your human template image
    template = cv2.imread('newfilename.jpg')  # Replace with your template image path
    if template is not None:
        track_specific_human(template)
    else:
        print("Error: Could not load template image")
