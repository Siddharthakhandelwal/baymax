from elevenlabs.client import ElevenLabs
from elevenlabs import play

client = ElevenLabs(api_key="sk_cad8d96e98ac67e9a9a6f3965a66b6c904d48acbae3907e7")

audio = client.text_to_speech.convert(
    text="Hi I am Baynax  how are you i am good how was your day , is the maths lecture intresting",
    voice_id="iP95p4xoKVk53GoZ742B",
    model_id="eleven_turbo_v2",
    output_format="mp3_44100_128",
)
play(audio)
