from groq import Groq
import requests
import base64
import os
import json

# Download the image using requests instead of curl
image_url = "https://bay-max-alpha.vercel.app/api/latest-pdf"
image_path = "newfilename.jpg"

response = requests.get(image_url)
if response.status_code == 200:
    with open(image_path, "wb") as f:
        f.write(response.content)
else:
    print("Failed to download image")
    exit()

# Convert image to Base64
with open(image_path, "rb") as image_file:
    base64_image = base64.b64encode(image_file.read()).decode("utf-8")

# Initialize Groq client
client = Groq(api_key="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")


