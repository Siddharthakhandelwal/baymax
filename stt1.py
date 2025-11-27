import speech_recognition as sr

def record_and_save_text(filename="output.txt"):
    recognizer = sr.Recognizer()

    # Use the default microphone (change index if using a Bluetooth mic)
    with sr.Microphone() as source:
	print("Listening... Speak now.")
	recognizer.energy_threshold = 200  # Set a fixed threshold value (adjust as needed)
	recognizer.adjust_for_ambient_noise(source)  # Reduce background noise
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
record_and_save_text()
