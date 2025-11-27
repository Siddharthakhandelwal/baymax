from picamera2 import Picamera2
import cv2
import numpy as np
import math

def initialize_camera():
    """Initialize Pi Camera"""
    picam2 = Picamera2()
    preview_config = picam2.create_preview_configuration()
    picam2.configure(preview_config)
    picam2.start()
    return picam2

def calculate_distance(point1, point2):
    """Calculate Euclidean distance between two points"""
    return math.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)

def measure_human_distance():
    # Initialize camera
    picam2 = initialize_camera()
    
    # Create window
    cv2.namedWindow('Distance Measurement', cv2.WINDOW_NORMAL)
    
    try:
        while True:
            # Capture frame
            frame = picam2.capture_array()
            
            # Get frame dimensions
            height, width = frame.shape[:2]
            center_point = (width // 2, height // 2)
            
            # Initialize HOG descriptor for human detection
            hog = cv2.HOGDescriptor()
            hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
            
            # Detect humans
            boxes, weights = hog.detectMultiScale(
                frame,
                winStride=(8, 8),
                padding=(4, 4),
                scale=1.05
            )
            
            # Draw center point (origin)
            cv2.circle(frame, center_point, 5, (0, 0, 255), -1)
            cv2.putText(frame, "Origin (0,0)", (center_point[0] + 10, center_point[1]),
                      cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Draw coordinate system
            cv2.line(frame, (center_point[0], 0), (center_point[0], height), (0, 0, 255), 1)
            cv2.line(frame, (0, center_point[1]), (width, center_point[1]), (0, 0, 255), 1)
            
            if len(boxes) > 0:
                for (x, y, w, h) in boxes:
                    # Calculate human center point
                    human_center = (x + w//2, y + h//2)
                    
                    # Draw bounding box
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    
                    # Draw human center point
                    cv2.circle(frame, human_center, 5, (255, 0, 0), -1)
                    
                    # Calculate relative coordinates from origin
                    rel_x = human_center[0] - center_point[0]
                    rel_y = center_point[1] - human_center[1]  # Inverted Y for traditional coordinate system
                    
                    # Calculate Euclidean distance
                    distance = calculate_distance(center_point, human_center)
                    
                    # Draw line from origin to human
                    cv2.line(frame, center_point, human_center, (255, 0, 0), 2)
                    
                    # Display information
                    info_text = [
                        f"Position: ({rel_x}, {rel_y})",
                        f"Distance: {distance:.1f} pixels",
                        f"Angle: {math.degrees(math.atan2(rel_y, rel_x)):.1f} degrees"
                    ]
                    
                    for i, text in enumerate(info_text):
                        cv2.putText(frame, text, (10, 30 + i*30),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Display the frame
            cv2.imshow('Distance Measurement', frame)
            
            # Break loop with 'q' key
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        print("Stopping measurement...")
    
    finally:
        cv2.destroyAllWindows()
        picam2.stop()

if __name__ == "__main__":
    measure_human_distance()
