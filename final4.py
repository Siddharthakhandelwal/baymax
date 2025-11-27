import json
from elevenlabs.client import ElevenLabs
from elevenlabs import play
import speech_recognition as sr
import subprocess
import time
from picamera2 import Picamera2
import serial
import requests
import cv2
import base64
from groq import Groq

class Baymax:
    def __init__(self):
        self.groq_client = Groq(api_key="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")
        self.eleven_labs_client = ElevenLabs(api_key="sk_0e4986f9d5d486fb0545f57434b7e1194b95488a16e63aab")
        self.recognizer = sr.Recognizer()
        
        # Initialize camera
        self.picam2 = Picamera2()
        self.picam2.configure(self.picam2.create_still_configuration())
        self.picam2.start()
        
        # Initialize serial
        self.serial = serial.Serial("/dev/serial0", 9600, timeout=1)
        time.sleep(2)

    def update_page(self, page):
        data = json.dumps({"page": page})
        subprocess.run([
            "curl", "-X", "POST",
            "https://baymax-ui.vercel.app/api/page-tracking",
            "-H", "Content-Type: application/json",
            "-d", data
        ])

    def text_to_speech(self, text):
        try:
            audio = self.eleven_labs_client.text_to_speech.convert(
                text=text,
                voice_id="JBFqnCBsd6RMkjVDRZzb",
                model_id="eleven_multilingual_v2",
                output_format="mp3_44100_128"
            )
            play(audio)
        except:
            self.text_to_speech("I am sorry, I am unable to speak right now")

    def speech_to_text(self):
        try:
            with sr.Microphone() as source:
                print("Listening...")
                self.recognizer.adjust_for_ambient_noise(source)
                audio = self.recognizer.listen(source)
            text = self.recognizer.recognize_google(audio)
            print(text)
            return text.lower()
        except:
            return None

    def call_arduino(self, command):
        self.serial.write(command.encode())

    def check_emotion(self):
        image = self.picam2.capture_array()
        _, buffer = cv2.imencode(".bmp", image)
        image_base64 = base64.b64encode(buffer).tobytes().decode("utf-8")
        
        response = requests.post(
            "http://192.168.137.34:8000/get_results",
            json={"image": image_base64}
        )
        return response.json()

    def receive_serial_data(self):
        if self.serial.in_waiting > 0:
            return self.serial.readline().decode().strip()
        return None

    def medical_chat(self, message):
        chat_completion = self.groq_client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a medical assistant or pharmacist. Behave formally and precisely. "
                            "Keep patients calm and ensure understanding. Keep them motivated and comfortable. "
                            "You have medicines: paracetamol, alegra and calpol. Return just the medicine name "
                            "if recommending, otherwise provide medical advice."
                },
                {
                    "role": "user",
                    "content": message
                }
            ],
            model="llama-3.3-70b-versatile"
        )
        return chat_completion.choices[0].message.content

    def therapy_chat(self, message):
        chat_completion = self.groq_client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a therapist. Be formal and precise. Console and comfort the user. "
                            "Make them laugh. Use their name if provided. Keep responses under 25 words. "
                            "Just say 'thank you' for appreciation."
                },
                {
                    "role": "user",
                    "content": message
                }
            ],
            model="llama-3.3-70b-versatile"
        )
        return chat_completion.choices[0].message.content

    def main_chat(self, message):
        chat_completion = self.groq_client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are an AI agent that returns one of these options based on user input: "
                            "medicalsupport(), scan(), emotionalchat(), bruise_spray(). "
                            "If unclear, ask for clarification. If not medical/physical, return default()"
                },
                {
                    "role": "user",
                    "content": message
                }
            ],
            model="llama-3.3-70b-versatile"
        )
        return chat_completion.choices[0].message.content

    def check_temperature(self):
        self.text_to_speech("Let us check your body temperature first, Place your forehead on my palm")
        self.call_arduino("2")
        time.sleep(2)
        temp = int(self.receive_serial_data())
        return temp

    def dispense_medication(self, medication):
        if medication == "paracetamol":
            self.call_arduino("3")
            self.update_page(5)
        elif medication == "calpol":
            self.call_arduino("4")
            self.update_page(6)
        elif medication == "alegra":
            self.call_arduino("5")
            self.update_page(7)
        self.text_to_speech("Here you go, if you are not allergic to this medicine, I recommend you not use it")

    def run(self):
        while True:
            user_input = self.speech_to_text()
            if not user_input:
                break

            if "hello baymax" in user_input or "hi baymax" in user_input or "remix" in user_input:
                self.call_arduino("1")
                self.text_to_speech("Hi, I am baymax your personal healthcare companion, how may I help you today?")
                
         
                query = self.speech_to_text()
                if not query:
                    continue

                action = self.main_chat(query)
                
                if "medicalsupport()" in action:
                    self.text_to_speech("Can I check your temperature?")
                    response = self.speech_to_text()
                    new_action=self.main_chat(response)
                    if "emotionalchat()" in new_action or "bruise()" in new_action or "scan()" in new_action:
                        action=new_action
                        break
                    
                    if "yes" in response:
                        self.update_page(3)
                        temp = self.check_temperature()
                        self.update_page(4)
                        
                        if temp > 37:
                            self.text_to_speech("Your temperature is higher than normal, describe what you feel")
                        else:
                            self.text_to_speech("Your temperature seems normal, what is troubling you?")
                        
                        while True:
                            user_input = self.speech_to_text()
                            if not user_input or "thank you" in user_input or "bye" in user_input:
                                break
                            
                            response = self.medical_chat(user_input)
                            
                            self.text_to_speech(response)
                            if "emotionalchat()" in new_action or "bruise()" in new_action or "scan()" in new_action:
                                action=new_action
                                break
                            if response in ["paracetamol", "calpol", "alegra"]:
                                self.dispense_medication(response)
                                break
               
                elif "emotionalchat()" in action:
                    self.text_to_speech("Tell me what is disturbing you today?")
                    while True:
                        user_input = self.speech_to_text()
                        new_action=self.main_chat(user_input)
                        if "medicalsupport()" in new_action or "bruise()" in new_action or "scan()" in new_action:
                                action=new_action
                                break
                        if not user_input or "thank you" in user_input or "bye" in user_input:
                            break
                        self.text_to_speech(self.therapy_chat(user_input))
              
                elif "bruise()" in action:
                    self.text_to_speech("I have a pain treating spray for you, should I apply it?")
                    answer = self.speech_to_text()
                    new_action=self.main_chat(user_input)
                    if "medicalsupport()" in new_action or "emotionalchat()" in new_action or "scan()" in new_action:
                            action=new_action
                            break
                    if "yes" in answer:
                        self.call_arduino("6")
                        self.update_page(8)
                    else:
                        self.text_to_speech("Have a great day bye bye!")
                
                elif "scan()" in action:
                    self.text_to_speech("Do you want some scans?")
                    self.update_page(9)
                    user_input = self.speech_to_text()
                    
                    if user_input and "thank you" not in user_input and "bye" not in user_input:
                        self.text_to_speech("What type of scan do you want to perform?")
                        scan_type = self.speech_to_text()
                        time.sleep(10)
                        api_url = "http://192.168.29.145:5000/predict"
                        response = requests.post(api_url)
                        time.sleep(10)
                        if scan_type in ["xray", "report", "mri"]:
                            # Add scan analysis here
                            self.update_page(10)
                            self.text_to_speech("Thank you")

    def cleanup(self):
        self.picam2.stop()
        self.serial.close()

if __name__ == "__main__":
    baymax = Baymax()
    try:
        baymax.run()
    except KeyboardInterrupt:
        baymax.cleanup()
