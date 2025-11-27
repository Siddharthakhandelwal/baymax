import serial
import time

# Open serial connection to Arduino (Adjust the port if needed)
ser = serial.Serial('/dev/serial0', 9600, timeout=1)
time.sleep(2)  # Allow Arduino to initialize

while True:
    num = input("Enter a number (1-5) to send: ")
    
    if num in ['1','2','3','4','5']:  # Validate input
        ser.write(num.encode())  # Send number as a byte
        print(f"Sent: {num}")
    else:
        print("Invalid input! Enter a number between 1-5.")
