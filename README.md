# Desktop-AI-Assistant
A modern Python desktop application featuring real-time speech-to-text input, offline text-to-speech output, and conversational AI.

---

## Features

- **Chat interface** — Send messages and receive AI responses in a clean, scrollable chat window
- **Voice input** — Click "Ask" to speak your query; speech is transcribed automatically via Google Speech Recognition
- **Text-to-speech** — Every AI response has a 🔊 button to read it aloud using the system TTS engine
- **Conversation history** — Full chat context is maintained and sent with each request
- **New Chat** — Reset the conversation at any time

---

## Project Structure

```
├── GUI.py               # Main application window and UI logic
├── Speech_to_Text.py    # Microphone input → text transcription
├── Text_to_Speech.py    # Text → spoken audio output
├── .env                 # API key (not committed to version control)
└── requirements.txt     # Python dependencies
```

---

## Requirements

- Python 3.9+
- A microphone (for voice input)
- An [OpenRouter](https://openrouter.ai/) API key

---

## Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/your-username/the-goat.git
   cd the-goat
   ```

2. **Create and activate a virtual environment** (recommended)

   ```bash
   python -m venv venv
   source venv/bin/activate      # macOS / Linux
   venv\Scripts\activate         # Windows
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

   Key packages used:

   | Package | Purpose |
   |---|---|
   | `customtkinter` | Modern themed UI widgets |
   | `openai` | OpenRouter-compatible API client |
   | `speechrecognition` | Microphone capture and Google STT |
   | `pyttsx3` | Offline text-to-speech engine |
   | `python-dotenv` | Load environment variables from `.env` |

   > **Note:** On some systems `speechrecognition` also requires `PyAudio`. Install it with:
   > ```bash
   > pip install pyaudio
   > ```
   > On Windows you may need a pre-built wheel: `pip install pipwin && pipwin install pyaudio`

4. **Configure your API key**

   Create a `.env` file in the project root:

   ```
   OPENROUTER_API_KEY=your_openrouter_api_key_here
   ```

---

## Usage

```bash
python GUI.py
```

| Action | How |
|---|---|
| Send a text message | Type in the input box and press **Enter** or click **Send** |
| Send a voice message | Click **Ask**, speak, then wait for transcription |
| Cancel voice recording | Click **Asking...** while the mic is open |
| Read a response aloud | Click the **🔊** button on any AI message |
| Start a new conversation | Click **New Chat** in the top-right corner |

---

## Configuration

The model and system prompt can be changed directly in `GUI.py`:

```python
MODEL_NAME = "openrouter/owl-alpha"   # Any OpenRouter model string

chat_history = [
    {"role": "system", "content": "You are a helpful, concise AI assistant."}
]
```

Speech recognition settings are in `Speech_to_Text.py`:

```python
r.pause_threshold = 1.0    # Seconds of silence before stopping
r.energy_threshold = 300   # Microphone sensitivity
```

TTS voice and speed can be adjusted when calling `Text_to_Speech`:

```python
Text_to_Speech(text, rate=175, volume=1.0)
```

---

## Troubleshooting

**No audio input detected**
Make sure your microphone is connected and set as the system default input device.

**`PyAudio` installation fails**
On Linux, install the system-level dependency first: `sudo apt-get install portaudio19-dev`

**API errors in the chat**
Verify your `OPENROUTER_API_KEY` in `.env` is valid and that your OpenRouter account has credits.

**TTS produces no sound**
`pyttsx3` uses the system TTS engine. Ensure your OS has a voice installed (SAPI5 on Windows, espeak/espeak-ng on Linux, NSSpeechSynthesizer on macOS).

---
