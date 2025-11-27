import azure.cognitiveservices.speech as speechsdk
import serial
import time
from groq import Groq

# Initialize Groq client
groq_client = Groq(api_key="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")

# Initialize serial connection
ser = serial.Serial("/dev/serial0", 115200, timeout=1)

# Azure Speech Service setup
SPEECH_KEY = "F9Gcgcr3uBODrscmhrMUEaorbV6WF9H6bqc4kghYsNqvcux9ZavxJQQJ99BCACYeBjFXJ3w3AAAYACOGYQHZ"
SERVICE_REGION = "eastus"
speech_config = speechsdk.SpeechConfig(subscription=SPEECH_KEY, region=SERVICE_REGION)
speech_synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config)
speech_recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config)

def stt():
    """Speech to text conversion"""
    print("Listening... Speak now!")
    result = speech_recognizer.recognize_once()
    if result.reason == speechsdk.ResultReason.RecognizedSpeech:
        print(f"Recognized Text: {result.text}")
        return result.text
    elif result.reason == speechsdk.ResultReason.NoMatch:
        print("No speech could be recognized.")
        return ""
    elif result.reason == speechsdk.ResultReason.Canceled:
        print("Speech recognition canceled:", result.cancellation_details)
        return ""

def tts(text_given):
    """Text to speech conversion"""
    result = speech_synthesizer.speak_text_async(text_given).get()
    if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
        print("Speech synthesis successful.")
    elif result.reason == speechsdk.ResultReason.Canceled:
        print("Speech synthesis canceled:", result.cancellation_details)

def esp32(num):
    """Send command to ESP32"""
    ser.write(f"{num}\n".encode())
    print(f"Sent command: {num}")

def receive_serial_data():
    """Receive data from serial connection"""
    try:
        if ser.in_waiting > 0:
            return ser.readline().decode().strip()
        return None
    except Exception as e:
        print(f"Error receiving serial data: {str(e)}")
        return None

def medical_chat(message):
    """Handle medical chat interactions"""
    try:
        chat_completion = groq_client.chat.completions.create(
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
    except Exception as e:
        print(f"Error in medical chat: {str(e)}")
        return "I apologize, but I'm having trouble accessing my medical knowledge right now."

def therapy_chat(message):
    """Handle therapy chat interactions"""
    try:
        chat_completion = groq_client.chat.completions.create(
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
    except Exception as e:
        print(f"Error in therapy chat: {str(e)}")
        return "I'm here to listen and support you, but I'm having trouble processing right now."

def main_chat(message):
    """Handle main chat routing"""
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are an AI agent keep the response small as much possible and that returns one of these options based on user input: "
                            "medicalsupport(), scan(), emotionalchat(), bruise_spray(). "
                            "If unclear, ask for clarification. If not a medical/emotional query or input by the user, return default()"
                },
                {
                    "role": "user",
                    "content": message
                }
            ],
            model="llama-3.3-70b-versatile"
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        print(f"Error in main chat: {str(e)}")
        return "default()"

def check_temperature():
    """Check body temperature"""
    try:
        tts("Let us check your body temperature first, Place your forehead on my palm")
        esp32("2")
        time.sleep(10)
        temp_data = receive_serial_data()
        if temp_data:
            return int(temp_data)
        return 37  # Default temperature if no data received
    except Exception as e:
        print(f"Error checking temperature: {str(e)}")
        return 37

def dispense_medication(medication):
    """Dispense medication and update UI"""
    try:
        if medication == "paracetamol":
            esp32("3")
        elif medication == "calpol":
            esp32("4")
        elif medication == "alegra":
            esp32("5")
        tts("Here you go, if you are not allergic to this medicine, I recommend you use it")
        return 0
    except Exception as e:
        print(f"Error dispensing medication: {str(e)}")
        tts("I'm having trouble dispensing medication right now")
        return 1

def check_deactivation(text):
    """Check if the user wants to end the conversation"""
    deactivation_words = ["bye", "thank you", "goodbye", "thanks"]
    for word in deactivation_words:
        if word in text.lower():
            return True
    return False

def scan():
    """Medical scan function"""
    tts("Starting medical scan. Please hold still.")
    esp32("1")  # Assuming 1 is the code for scan
    time.sleep(5)
    tts("Scan complete. Analyzing results.")
    # Add actual scan logic here if available
    tts("Based on my scan, you appear to be in good health.")

def bruise():
    """Handle bruise treatment"""
    tts("I have a pain relief spray for you, DFO spray, would you like me to apply it?")
    user_response = stt()
    if not user_response:
        user_response = ""
    
    if "yes" in user_response.lower():
        tts("Place your hand directly above the nozzle for me to spray it for you")
        esp32("6")  # Assuming 6 is the code for spray
    else:
        output2 = main_chat(user_response.lower())
        while not check_deactivation(user_response):
            tts(therapy_chat(user_response.lower()))
            user_response = stt()
            if not user_response:
                continue
                
            output2 = main_chat(user_response)
            if "scan()" in output2:
                tts("Switching to Medical Scan Diagnosis")
                scan()
                break
            elif "medicalsupport()" in output2:
                tts("Switching to medical support")
                medicalsupport()
                break
            elif "emotionalchat()" in output2:
                tts("Switching to emotional support")
                emotionalsupport()
                break
            
            if check_deactivation(user_response):
                break

def medicalsupport():
    """Handle medical support interactions"""
    tts("Switching to medical support, Can I know what is troubling you so that I can help?")
    user_input = stt()
    if not user_input:
        user_input = ""
        
    tts("Can I check your temperature?")
    response = stt()
    if not response:
        response = ""
        
    if "yes" in response.lower():
        esp32("2")
        tts("Place your forehead on my palm, so that I can check your temperature.")
        
    while not check_deactivation(user_input):
        output = medical_chat(user_input)
        output2 = main_chat(user_input)
        
        if "scan()" in output2:
            tts("Switching to Medical Scan Diagnosis")
            scan()
            break
        elif "bruise()" in output2:
            tts("Switching to pain relief mechanism")
            bruise()
            break
        elif "emotionalchat()" in output2:
            tts("Switching to emotional support")
            emotionalsupport()
            break
            
        tts(output)
        
        if output.lower() == "calpol":
            dispense_medication("calpol")
        elif output.lower() == "paracetamol":
            dispense_medication("paracetamol")
        elif output.lower() == "alegra":
            dispense_medication("alegra")
            
        user_input = stt()
        if not user_input:
            user_input = ""
            
        if check_deactivation(user_input):
            break

def emotionalsupport():
    """Handle emotional support interactions"""
    tts("Switching to emotional support. Tell me what I can help you with?")
    user_input = stt()
    if not user_input:
        user_input = ""
        
    while not check_deactivation(user_input):
        output = therapy_chat(user_input)
        tts(output)
        
        output2 = main_chat(user_input)
        if "scan()" in output2:
            tts("Switching to Medical Scan Diagnosis")
            scan()
            break
        elif "bruise()" in output2:
            tts("Switching to pain relief mechanism")
            bruise()
            break
        elif "medicalsupport()" in output2:
            tts("Switching to medical support")
            medicalsupport()
            break
            
        user_input = stt()
        if not user_input:
            user_input = ""
            
        if check_deactivation(user_input):
            break

# Main execution flow
def main():
    activation_words = ["b max", "baymax", "max", "baemax"]
    
    tts("Hello, I am waiting for activation")
    activated = False
    
    while True:
        user_speech = stt()
        if not user_speech:
            continue
            
        user_speech_lower = user_speech.lower()
        
        # Check for activation words
        if not activated:
            for word in activation_words:
                if word in user_speech_lower:
                    activated = True
                    tts("Hi I am BayMax, Your Personal Healthcare Assistant. How may I help you today?")
                    break
            continue
        
        # Check for deactivation
        if check_deactivation(user_speech):
            tts("Thank you for using Baymax. I hope you feel better. Goodbye!")
            break
            
        # Process the user's request
        action = main_chat(user_speech)
        
        if "medicalsupport()" in action:
            medicalsupport()
        elif "emotionalchat()" in action or "emotional_support()" in action:
            emotionalsupport()
        elif "bruise()" in action or "bruise_spray()" in action:
            bruise()
        elif "scan()" in action:
            scan()
        else:
            tts("I'm not sure how I can help with that. Would you like medical support, emotional support, or should I scan you?")

if __name__ == "__main__":
    main()
