from fastapi import FastAPI
from picamera2 import Picamera2
from PIL import Image
import numpy as np
import uvicorn
import threading
import requests
import cv2
import base64
# Initialize FastAPI
app = FastAPI()

# Initialize the camera once
picam2 = Picamera2()
picam2.start()


def capture_image():
    image=picam2.capture_array()
    is_success,buffer=cv2.imencode(".bmp",image)
    if not is_success:
        print("couldnt get the image in the buffer")
    image_bytes=buffer.tobytes()
    image_base64=base64.b64encode(image_bytes).decode("utf-8")
    api_url="http://192.168.137.34:8000/get_results"
    file=image_base64
    response=requests.post(api_url,json={"image":file})
    return response.json()

print(capture_image())
