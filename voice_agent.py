import queue
import re
from pathlib import Path

import numpy as np
import pyttsx3
import requests
import sounddevice as sd
import yaml
from faster_whisper import WhisperModel

# ---------- Settings ----------
OLLAMA_URL = "http://localhost:11434/api/chat"
SAMPLE_RATE = 16000
VOICE_NAME = "Daniel"  # clear male voice on macOS (British accent)

# ---------- Load Walter from agent config ----------
# Looks for agent.yaml next to this script, so it works no matter where you run it from
config_path = Path(__file__).resolve().parent / "agent.yaml"
config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
agent = config["agents"]["root"]

# Resolve model name and resource parameters dynamically
raw_model = agent["model"]
if "models" in config and raw_model in config["models"]:
    model_config = config["models"][raw_model]
    model = model_config.get("model", raw_model)
    temperature = model_config.get("temperature", 0.2)
    num_ctx = model_config.get("num_ctx", 2048)
else:
    model = raw_model.split("/", 1)[-1]
    temperature = 0.2
    num_ctx = 2048

AGENT_NAME = agent["description"].split(" - ")[0]

# ---------- Voice rules ----------
VOICE_RULES = """

Voice rules (your replies are spoken aloud through a speaker):
- Keep each reply to a few short sentences.
- Never use markdown, bullet points, numbered lists, emojis, or URLs.
- Give troubleshooting steps ONE at a time. Say the step, briefly say why
  it matters, then ask the user to tell you the result before continuing.
- Spell out commands naturally, for example "type ipconfig slash all".
- Use polite, friendly language and avoid filler words.
"""

SYSTEM_PROMPT = agent["instruction"] + VOICE_RULES

# ---------- Speech recognition ----------
# Optimized: tiny.en uses ~39 MB RAM (vs ~75 MB) and transcribes nearly instantaneously on M2
print("Loading speech recognition model (first run downloads it)...")
stt = WhisperModel("tiny.en", device="cpu", compute_type="int8")

history = []


# ---------- Recording ----------
def record() -> np.ndarray | None:
    """Press Enter to start, Enter again to stop."""
    q = queue.Queue()

    def callback(indata, frames, time, status):
        q.put(indata.copy())

    input("\nPress Enter to start talking...")
    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1,
                        dtype="float32", callback=callback):
        input("Listening... press Enter to stop.")

    chunks = []
    while not q.empty():
        chunks.append(q.get())
    return np.concatenate(chunks).flatten() if chunks else None


# ---------- Speech to text ----------
def transcribe(audio: np.ndarray) -> str:
    segments, _ = stt.transcribe(audio, language="en", vad_filter=True)
    return " ".join(s.text for s in segments).strip()


# ---------- Ask Ollama ----------
def ask_llm(text: str) -> str:
    history.append({"role": "user", "content": text})
    # Keep only the last 8 messages (4 conversation turns) to save compute & memory
    del history[:-8]

    r = requests.post(
        OLLAMA_URL,
        json={
            "model": model,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_ctx": num_ctx,
                "num_predict": 128,  # Caps speech replies to ~1-2 sentences for instant generation
            },
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}, *history],
        },
        timeout=120,
    )
    r.raise_for_status()
    reply = r.json()["message"]["content"]
    history.append({"role": "assistant", "content": reply})
    return reply


# ---------- Text to speech ----------
def clean_for_speech(text: str) -> str:
    text = re.sub(r"[*_`#>]", "", text)
    text = re.sub(r"https?://\S+", "", text)
    return text.strip()


def speak(text: str) -> None:
    engine = pyttsx3.init()
    engine.setProperty("rate", 175)
    for voice in engine.getProperty("voices"):
        if voice.name.lower().startswith(VOICE_NAME.lower()):
            engine.setProperty("voice", voice.id)
            break
    engine.say(clean_for_speech(text))
    engine.runAndWait()
    engine.stop()


# ---------- Main loop ----------
def main():
    print(f"{AGENT_NAME} is ready (model: {model}, context: {num_ctx}). Say 'quit' to exit.")
    speak(f"Hi, I'm {AGENT_NAME}. What network problem can I help you with?")

    while True:
        audio = record()
        if audio is None or len(audio) < SAMPLE_RATE * 0.3:
            print("Didn't catch that, please try again.")
            continue

        text = transcribe(audio)
        if not text:
            print("Couldn't make out any speech.")
            continue

        print(f"You said: {text}")

        if text.lower().strip(" .!?") in {"quit", "exit", "goodbye", "bye"}:
            print("Goodbye!")
            speak("Goodbye!")
            break

        try:
            reply = ask_llm(text)
        except requests.RequestException as e:
            print(f"Error communicating with LLM: {e}")
            speak("Sorry, there was an error communicating with the language model.")
            continue

        print(f"{AGENT_NAME}: {reply}")
        speak(reply)


if __name__ == "__main__":
    main()

