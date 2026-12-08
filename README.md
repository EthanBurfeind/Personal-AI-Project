# Walter: Personal AI Voice Assistant

Walter is a personal AI assistant I'm building from scratch. It runs AI models locally on my own hardware and helps with networking and defensive cybersecurity troubleshooting. You talk to it out loud and it answers out loud.

**Status:** in progress. Voice chat works. Per-topic memory is being built.

## What it does

- **Voice chat:** press Enter to talk; your speech is transcribed, sent to a local AI model, and the reply is spoken back
- **Networking and security focus:** Walter troubleshoots bottom-up through the OSI model, gives exact commands for your OS, shows full subnetting math, and sticks to safe, defensive advice
- **Runs locally:** no cloud AI service; models run on my own machines through Ollama

## Built with

- **Python**
- **Ollama** to run local models (Llama 3.2)
- **faster-whisper** for speech-to-text
- **pyttsx3** for text-to-speech
- **sounddevice** and **NumPy** for recording audio
- **YAML** config (`agent.yaml`) for Walter's personality and model settings

## How it works

1. Records your voice from the microphone
2. Transcribes it with faster-whisper (`tiny.en` model)
3. Sends the text plus recent conversation to Ollama's chat API
4. Cleans the reply for speech and reads it aloud with pyttsx3

## Run it

1. Install [Ollama](https://ollama.com) and pull the model: `ollama pull llama3.2`
2. Install the Python packages: `pip install -r requirements.txt`
3. Start the assistant: `python voice_agent.py`

## Roadmap

1. Save and load chat history per topic (SQLite), so a conversation can be paused and picked up later
2. Running summaries of each topic
3. Search across topics with ChromaDB
4. A web interface (Gradio, later FastAPI) reachable from my phone, laptop and desktop over Tailscale
5. MCP tools so Walter can take actions, each one approved by me first, running in a locked-down Docker container

The full plan is in [PLAN.md](PLAN.md), and the GPU hardware plan is in [HARDWARE.md](HARDWARE.md).

## Hardware

Runs on a Mac, a Windows desktop, and a self-hosted ZimaBoard 2 home server, all connected with Tailscale.
