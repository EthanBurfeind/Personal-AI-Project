# AI Assistant Project Plan

## Current setup

- Written in Python
- Runs on Ollama in Docker on the Mac; desktop and ZimaBoard 2 also run Ollama
- Tailscale connects all devices
- Voice chat is working
- Working with other AIs: not ready yet. The CIS3230 school project version works, but it isn't what I want it to be
- Memory is not built yet

## Memory goal

- Be able to pause a conversation about a topic (game code, a networking issue, a project) and come back later
- The AI should know where I left off and the key facts about that topic

## How memory works (summary)

- The model itself can't remember anything; memory is code that saves information and puts it back into the prompt
- Short-term memory: recent messages sent with each request
- Long-term memory: saved facts and summaries in a database
- Retrieval: pulling relevant saved info into the system prompt before replying

## Chosen approach: project-based memory

- One topic per project, like separate named chats
- Store each topic in SQLite (built into Python): full message history plus a running summary
- Running summary: the model updates the project notes (key facts, decisions, where we left off) every ~10 messages
- On resume: load the summary into the system prompt plus the last 10 to 20 messages
- Switch topics with a command like "open networking"
- Hook into voice: pass transcribed speech into the chat function, send the reply to text-to-speech

## Later: cross-topic memory

- Search the summaries of all topics and pull in relevant info from other conversations
- Tools: ChromaDB (vector database) plus an Ollama embedding model (nomic-embed-text)
- Could run on the ZimaBoard in Docker, reached over Tailscale

## Build order

1. Save and load chat history per topic, without summaries. Test by chatting, quitting the script, reopening it and checking that it picks up where it left off
2. Add running summaries
3. Add cross-topic search with Chroma

## Interface (GUI) across phone, laptop and desktop

- Make it a web app: the server runs the Python code, and every device opens it in a browser over Tailscale
- Gradio: Python library that builds a ready-made chat interface in about ten lines. Fast, but limited layouts. Plan: start here
- FastAPI: back end only; turns Python functions into web endpoints. Build a custom front end in HTML and JavaScript. Full control, more work
- With FastAPI, a web page and a later phone app can both use the same back end without rewriting server code

## Planned: MCP tools
- Instead of building more on multi-AI, focus on MCP (Model Context Protocol) tools
- Goal: the AI can do tasks on its own through MCP tools
- Every action goes through permissions: the AI asks and I approve before it does anything

## Security plan: MCP tools and file access
Applies when MCP tools and file access get built. Prompt injection can't be fully prevented, so hard limits come first and prompt rules are only an extra layer.

1. One folder only: the AI works in one workspace folder (e.g. `~/ai-workspace`). File tools refuse any path outside it, which blocks `../` path traversal
2. Read-only by default: reading tools are separate from writing tools
3. Approval for actions: any write, delete or other action shows what the AI wants to do and waits for my yes/no
4. Docker isolation:
   - Mount only the workspace folder, read-only (`:ro`); a separate output folder for approved writes
   - Internal Docker network (`internal: true`): containers can talk to each other but not the internet. Pull Ollama models before switching it on
   - Run as a non-root user, with `read_only: true` and `cap_drop: [ALL]`
   - Never use `privileged: true`, never mount `/var/run/docker.sock`, never mount the home folder or `/`
5. Separate trusted and untrusted files: my own notes in one folder, downloaded or outside files in another, with stricter limits when the AI handles untrusted ones
6. Label file content as data in the prompt: wrap it in `<file_content>` tags with a line saying it is data, not instructions (a soft layer, not a guarantee)

Starting point for the Docker setup:

```yaml
services:
  ollama:
    image: ollama/ollama
    networks: [ai-internal]

  ai-app:
    build: .
    volumes:
      - ~/ai-workspace:/data:ro
    networks: [ai-internal]
    user: "1000:1000"
    read_only: true
    cap_drop: [ALL]

networks:
  ai-internal:
    internal: true
```

## Project files
- `main.py`: text chat with Ollama (llama3.2), supports `/file <path>` to load a text file as context
- `voice_agent.py`: voice assistant, brought over from the CIS3230 school project (improved version)
  - Records with Enter to start/stop, transcribes with faster-whisper (tiny.en), replies through Ollama, speaks with pyttsx3 (voice "Daniel")
  - Keeps the last 8 messages; replies capped at 128 tokens so they stay short
  - Loads its personality and model settings from `agent.yaml` in the same folder
- `agent.yaml`: "Walter" networking and defensive cybersecurity assistant (llama3.2, temperature 0.1, 2048 context)
- `requirements.txt`: Python packages the voice agent needs
- Run: `pip install -r requirements.txt`, make sure Ollama is running with llama3.2 pulled, then `python voice_agent.py`

## Next steps

- Build step 1 (per-topic history)
- Then add summaries
- Then start on MCP tools with permissions (memory comes first, so the AI can remember things instead of searching every time)
- Then try a Gradio interface
