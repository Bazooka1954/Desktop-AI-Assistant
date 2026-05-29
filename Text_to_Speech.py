import pyttsx3


def Text_to_Speech(text: str, rate: int = 175, volume: float = 1.0):
    """
    Speaks the given text using the system TTS engine.

    Args:
        text    : The string to speak.
        rate    : Words per minute  (default 175).
        volume  : Volume 0.0 – 1.0 (default 1.0).
    """
    if not text or not text.strip():
        return

    engine = pyttsx3.init()

    voices = engine.getProperty("voices")

    # Pick voice index 1 (usually female) if available, else fall back to 0
    voice_index = 1 if len(voices) > 1 else 0
    engine.setProperty("voice", voices[voice_index].id)

    engine.setProperty("rate", rate)
    engine.setProperty("volume", volume)

    engine.say(text)
    engine.runAndWait()
    engine.stop()