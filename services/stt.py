# Simple text-based input for demo (replace with Whisper for actual audio)
def transcribe_audio(audio_file: str) -> str:
    # Placeholder - integrate Whisper here
    return "I want to book an appointment with cardiologist tomorrow at 10 AM"

def detect_language(text: str) -> str:
    try:
        from langdetect import detect
        lang = detect(text)
        return lang if lang in ["en", "hi", "ta"] else "en"
    except:
        return "en"
