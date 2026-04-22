import edge_tts
import asyncio
import os

VOICE_MAP = {
    "en": "en-US-AriaNeural",
    "hi": "hi-IN-SwaraNeural",
    "ta": "ta-IN-PallaviNeural",
}

async def text_to_speech(text: str, lang: str = "en", output_file: str = "output.mp3"):
    voice = VOICE_MAP.get(lang, VOICE_MAP["en"])
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output_file)
    return output_file

def speak_sync(text: str, lang: str = "en", output_file: str = "output.mp3"):
    asyncio.run(text_to_speech(text, lang, output_file))
    return output_file
