from vosk import Model, KaldiRecognizer
import pyaudio

model = Model("path_to_vosk_model")  # Download model from https://alphacephei.com/vosk/models
recognizer = KaldiRecognizer(model, 16000)

p = pyaudio.PyAudio()
stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=4000)
stream.start_stream()

while True:
    data = stream.read(4000, exception_on_overflow=False)
    if recognizer.AcceptWaveform(data):
        print(recognizer.Result())  # Low latency output
