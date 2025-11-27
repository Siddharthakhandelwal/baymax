import azure.cognitiveservices.speech as speechsdk
import time
from groq import Groq

# Initialize Groq Client
groq_client = Groq(api_key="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")

# MOCKING Serial (ESP32 Not Connected)
ser = None  # Replaces: serial.Serial("/dev/ttyUSB0", 115200, timeout=1)

# Speech SDK Configuration
SPEECH_KEY = "F9Gcgcr3uBODrscmhrMUEaorbV6WF9H6bqc4kghYsNqvcux9ZavxJQQJ99BCACYeBjFXJ3w3AAAYACOGYQHZ"
SERVICE_REGION = "eastus"
speech_config = speechsdk.SpeechConfig(subscription=SPEECH_KEY, region=SERVICE_REGION)
speech_synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config)
speech_recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config)


def stt():
    print("Listening... Speak now!")
    result = speech_recognizer.recognize_once()
    if result.reason == speechsdk.ResultReason.RecognizedSpeech:
        print(f"Recognized Text: {result.text}")
        return result.text
    else:
        print("No speech recognized.")
        return "hello"


def tts(text_given):
    print(f"[TTS] {text_given}")
    result = speech_synthesizer.speak_text_async(text_given).get()
    if result.reason != speechsdk.ResultReason.SynthesizingAudioCompleted:
        print("Speech synthesis failed")


def esp32(num):
    print(f"[Mock] Would send to ESP32: {num}")


def receive_serial_data():
    print("[Mock] Receiving serial data...")
    return "36"  # fake temp


def medical_chat(message):
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a medical assistant or pharmacist. Behave formally and precisely. You have medicines: paracetamol, alegra and calpol. Return just the medicine name if recommending, otherwise provide medical advice."},
                {"role": "user", "content": message}
            ],
            model="llama-3.3-70b-versatile"
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"[Error] Medical chat: {str(e)}"


def therapy_chat(message):
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a therapist. Be formal and precise. Console and comfort the user. Make them laugh. Use their name if provided. Keep responses under 25 words."},
                {"role": "user", "content": message}
            ],
            model="llama-3.3-70b-versatile"
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"[Error] Therapy chat: {str(e)}"


def main_chat(message):
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are an AI agent. Return one of: medicalsupport(), scan(), emotionalsupport(), bruise(). If unclear, ask for clarification. If not medical/emotional, return default()."},
                {"role": "user", "content": message}
            ],
            model="llama-3.3-70b-versatile"
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return "default()"


def check_temperature():
    tts("Let us check your body temperature. Place your forehead on my palm.")
    esp32("2")
    time.sleep(1)
    return int(receive_serial_data())


def dispense_medication(medication):
    print(f"[Mock] Dispensing: {medication}")
    tts(f"Here you go. If you're not allergic, I suggest taking {medication}.")
    return 0


def check_d(x):
    return not any(word in x for word in ["bye", "thank you"])


def bruise():
    tts("I have a pain relief spray. Want me to apply it?")
    user_response = stt()
    if "yes" in user_response.lower():
        tts("Place your hand above the nozzle for spray.")
        esp32("2")
    else:
        while check_d(user_response):
            tts(therapy_chat(user_response))
            next_action = main_chat(user_response)
            if next_action == "scan()":
                scan()
                break
            elif next_action == "medicalsupport()":
                medicalsupport()
                break
            elif next_action == "emotionalsupport()":
                emotionalsupport()
                break


def medicalsupport():
    tts("What’s troubling you?")
    user_input = stt()
    tts("Can I check your temperature?")
    response = stt()
    if "yes" in response.lower():
        temp = check_temperature()
        tts(f"Your temperature is {temp}°C")
    while check_d(user_input):
        output = medical_chat(user_input)
        next_action = main_chat(user_input)
        if next_action == "scan()":
            scan()
            break
        elif next_action == "bruise()":
            bruise()
            break
        elif next_action == "emotionalsupport()":
            emotionalsupport()
            break
        tts(output)
        if output in ["calpol", "paracetamol", "alegra"]:
            dispense_medication(output)
        user_input = stt()


def emotionalsupport():
    tts("Tell me what's on your mind.")
    user_input = stt()
    while check_d(user_input):
        tts(therapy_chat(user_input))
        next_action = main_chat(user_input)
        if next_action == "scan()":
            scan()
            break
        elif next_action == "bruise()":
            bruise()
            break
        elif next_action == "medicalsupport()":
            medicalsupport()
            break
        user_input = stt()


def scan():
    tts("Scanning functionality not implemented yet.")


# === Main Program ===
user_input = stt()
user = user_input.lower()
activation = ["baymax", "b max", "max", "baemax"]

if any(name in user for name in activation):
    tts("Hi, I am BayMax, your personal healthcare assistant. How may I help you today?")

while "bye" not in user_input.lower():
    user_input = stt()
    action = main_chat(user_input)
    if "medicalsupport()" in action:
        medicalsupport()
    elif "emotionalsupport()" in action:
        emotionalsupport()
    elif "bruise()" in action:
        bruise()
    elif "scan()" in action:
        scan()
    else:
        tts("I'm not sure how to help with that. Can you rephrase?")
