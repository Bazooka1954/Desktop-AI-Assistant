import speech_recognition as sr


def Speech_to_Text():
    """
    Listens from the microphone and returns the recognised text.
    Returns None if nothing was understood or a network error occurred.
    """
    r = sr.Recognizer()
    r.pause_threshold = 1.0          # seconds of silence before stopping
    r.energy_threshold = 300         # mic sensitivity

    with sr.Microphone() as source:
        print("[STT] Adjusting for ambient noise…")
        r.adjust_for_ambient_noise(source, duration=0.5)
        print("[STT] Listening…")

        try:
            audio = r.listen(source, timeout=10, phrase_time_limit=15)
        except sr.WaitTimeoutError:
            print("[STT] No speech detected within timeout.")
            return None

    try:
        text = r.recognize_google(audio)
        print(f"[STT] Recognised: {text}")
        return text
    except sr.UnknownValueError:
        print("[STT] Could not understand audio.")
        return None
    except sr.RequestError as e:
        print(f"[STT] Google API error: {e}")
        return None