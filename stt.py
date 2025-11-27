import speech_recognition as sr

def record_and_save_text(filename="output.txt"):
    recognizer = sr.Recognizer()

    # Use the default microphone (change index if using a Bluetooth mic)
    with sr.Microphone() as source:
        print("Listening... Speak now.")
        recognizer.adjust_for_ambient_noise(source)  # Reduce background noise
        recognizer.energy_threshold=500
        recognizer.pause_threshold=500
        recognizer.non_speaking_duration = 0.5
        recognizer.dynamic_energy_threshold = True
	audio = recognizer.listen(source)

    try:
        print("Processing speech...")
        text = recognizer.recognize_google(audio)  # Convert speech to text
        print("You said:", text)

        # Save the text to a file
        with open(filename, "w") as file:
            file.write(text)

        print(f"Text saved to {filename}")

    except sr.UnknownValueError:
        print("Sorry, could not understand the audio.")
    except sr.RequestError:
        print("Could not request results, check your internet connection.")

# Run the function
record_and_save_text()
