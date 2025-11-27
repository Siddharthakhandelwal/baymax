import pyttsx3
import time

def tts(text):
    engine = pyttsx3.init()

    # Set speech rate (slow for Baymax-like speech)
    engine.setProperty('rate',150)  # Adjust as needed (default ~200)

    # Set volume (Baymax speaks clearly but not too loud)
    engine.setProperty('volume', 1)

    # Choose a robotic/neutral voice
    voices = engine.getProperty('voices')
    
    # Print available voices to find a suitable one
    for index, voice in enumerate(voices):
        print(f"Voice {index}: {voice.name}, ID: {voice.id}, Language: {voice.languages}")

    # Try selecting a more robotic/neutral voice (adjust index based on available voices)
    engine.setProperty('voice', voices[0].id)  # Change index as needed

    # Split text to insert slight pauses (imitating Baymax’s segmented speech)
    words = text.split()
    for word in words:
        engine.say(word)
        engine.runAndWait()
        time.sleep(0.1)  # Small pause for a Baymax effect

# Example usage
text = "Hello. I am Baymax. Your personal healthcare companion."
tts(text)

