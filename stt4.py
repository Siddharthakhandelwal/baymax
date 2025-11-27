import speech_recognition as sr

def record_and_save_text(filename="output.txt"):
    recognizer = sr.Recognizer()

    # List available microphones (use the correct one for Bluetooth if necessary)
    print("Available microphones:")
    for i, microphone in enumerate(sr.Microphone.list_microphone_names()):
        print(f"{i}: {microphone}")

    # Use the default microphone (change index if using a Bluetooth mic)
    with sr.Microphone() as source:
        print("Listening... Speak now.")
        recognizer.energy_threshold = 200
        recognizer.adjust_for_ambient_noise(source)  # Reduce background noise
        recognizer.pause_threshold = 1.0
        recognizer.dynamic_energy_threshold = True  # Automatically adjust energy threshold
        audio = recognizer.listen(source)

    try:
        print("Processing speech...")
        text = recognizer.recognize_google(audio)  # Convert speech to text
        print("You said:", text)

        # Save the text to a file (append mode to avoid overwriting)
        with open(filename, "a") as file:
            file.write(text + "\n")  # Newline after each entry
        print(f"Text saved to {filename}")

    except sr.UnknownValueError:
        print("Sorry, could not understand the audio.")
    except sr.RequestError:
        print("Could not request results, check your internet connection.")
    except Exception as e:
        print(f"An error occurred: {e}")

# Example usage:
record_and_save_text()
