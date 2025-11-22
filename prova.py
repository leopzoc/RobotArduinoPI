from elevenlabs import ElevenLabs, VoiceSettings
from elevenlabs.play import play

client = ElevenLabs(api_key="7fbf39654f4034e31f75fba912782b8e501e8ff37775a7fad46df00c147806c5")

audio = client.text_to_speech.convert(
    text="Ciao Leonardo, questo è un test di Eleven Labs!",
    voice_id="sKbNSlHXq99bttvf8rRF",
    model_id="eleven_multilingual_v2",
    output_format="mp3_44100_128",
    voice_settings=VoiceSettings(
        stability=0.50,
        similarity_boost=0.75,
        style=0.20
    )
)

play(audio)
