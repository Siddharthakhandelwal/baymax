import speech_recognition as sr

for index, mic in enumerate(sr.Microphone.list_microphone_names()):
    print(f"Microphone {index}: {mic}")

