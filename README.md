# Voice-Enabled To-Do List Agent

A complete voice-enabled To-Do list agent built using the Groq API. It uses `llama-3.3-70b-versatile` for tool-calling, Whisper for speech-to-text, and `pyttsx3` for local text-to-speech feedback.

## Prerequisites

- Python 3.10+
- A Groq API key

## Setup Instructions

1. **Install Dependencies:**
   Install all the required Python packages by running:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment Variables:**
   A `.env` file has been provided in the directory. Open it and replace `your_groq_api_key_here` with your actual Groq API key.
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

## Running the Agent

### Voice Mode (Default)
The agent runs in voice mode by default. You will be prompted to press `Enter` to start recording a 3-second audio chunk.

```bash
python main.py
```

### Text Mode (Fallback)
If you do not have a microphone connected, or you are running into microphone permission errors, you can test the application via text using the `--text` flag:

```bash
python main.py --text
```

## Available Commands (Natural Language Examples)
- "Add a task to buy groceries tomorrow with high priority"
- "List all my pending tasks"
- "Mark task 1 as done"
- "Update task 2 title to finish homework"
- "Delete task 1"
- "Exit" or "Quit" or "Bye" to terminate the script.
