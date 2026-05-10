import os
import argparse
import time
import json
import tempfile
import numpy as np
import scipy.io.wavfile as wavfile
import sounddevice as sd
import win32com.client
import pythoncom
from dotenv import load_dotenv
from groq import Groq

import memory
import tools

# Load environment variables
load_dotenv()

# Check API key
if not os.environ.get("GROQ_API_KEY"):
    print("Error: GROQ_API_KEY environment variable not found. Please set it in your .env file.")
    exit(1)

# Initialize Groq client
client = Groq()

def speak(text: str):
    print(f"Assistant: {text}")
    try:
        # Re-initialize COM for the current thread (required by Streamlit)
        pythoncom.CoInitialize()
        tts_engine = win32com.client.Dispatch("SAPI.SpVoice")
        tts_engine.Speak(text)
    except Exception as e:
        print(f"[TTS Error: {e}]")

def record_audio(duration: int = 3, samplerate: int = 16000) -> str:
    print(f"Recording for {duration} seconds...")
    try:
        recording = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1, dtype=np.int16)
        sd.wait()
        print("Recording complete.")
        
        # Save to temp file
        temp_dir = tempfile.gettempdir()
        file_path = os.path.join(temp_dir, "temp_recording.wav")
        wavfile.write(file_path, samplerate, recording)
        return file_path
    except Exception as e:
        print(f"Microphone error: {e}")
        return ""

def transcribe_audio(file_path: str) -> str:
    if not file_path or not os.path.exists(file_path):
        return ""
        
    try:
        with open(file_path, "rb") as file:
            transcription = client.audio.transcriptions.create(
                file=(file_path, file.read()),
                model="whisper-large-v3"
            )
        return transcription.text.strip()
    except Exception as e:
        print(f"Transcription error: {e}")
        return ""

def get_system_prompt() -> str:
    snapshot = memory.get_todo_snapshot()
    return f"""You are a friendly, helpful voice assistant managing a to-do list for the user.
Your output will be spoken aloud by a text-to-speech engine, so keep your responses concise, conversational, and natural.
Always confirm actions out loud. When a task is added or deleted, you MUST say that it was "added" or "deleted", but do NOT read out the full list.
ONLY read out the full list of remaining tasks if the user explicitly asks for their tasks or asks what is remaining. When asked, you MUST read out what tasks are there in the list one by one. Do not just give a count.
IMPORTANT RULES FOR TOOL CALLING:
1. You have tools to add, delete, update, list, and mark tasks as done. You MUST use these tools to modify the to-do list.
2. When calling a tool, your arguments MUST be a single valid JSON object. NEVER use an array (e.g., do not use `[`).
3. Do not just pretend to add a task in text; actually invoke the tool.

{snapshot}
"""

def chat_step(messages: list) -> list:
    """Sends the current messages to Groq and handles any tool calls."""
    try:
        # Update system prompt with latest snapshot
        messages[0] = {"role": "system", "content": get_system_prompt()}
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            tools=tools.tool_definitions,
            tool_choice="auto",
            temperature=0.2,
            parallel_tool_calls=False
        )
        
        response_message = response.choices[0].message
        
        # Append assistant message properly formatted for Python dict list
        assistant_msg = {"role": "assistant"}
        if response_message.content:
            assistant_msg["content"] = response_message.content
        if response_message.tool_calls:
            assistant_msg["tool_calls"] = [
                {
                    "id": tool.id,
                    "type": "function",
                    "function": {
                        "name": tool.function.name,
                        "arguments": tool.function.arguments
                    }
                } for tool in response_message.tool_calls
            ]
        messages.append(assistant_msg)
        
        # Check if the model wanted to call a function
        if response_message.tool_calls:
            for tool_call in response_message.tool_calls:
                # Execute the function
                function_response = tools.execute_tool(tool_call)
                
                # Append the function response to messages
                messages.append({
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": tool_call.function.name,
                    "content": function_response,
                })
            
            # Call Groq again to get the final response from the model
            final_response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages
            )
            final_message = final_response.choices[0].message
            messages.append({"role": "assistant", "content": final_message.content})
            
        return messages
    except Exception as e:
        print(f"API error: {e}")
        return messages

def main():
    parser = argparse.ArgumentParser(description="Voice-enabled To-Do list agent")
    parser.add_argument("--text", action="store_true", help="Run in text-only mode without microphone")
    args = parser.parse_args()
    
    print("Welcome to your Voice To-Do List Agent!")
    if args.text:
        print("Running in TEXT fallback mode.")
    else:
        print("Running in VOICE mode. Please ensure your microphone is connected.")
        
    messages = [
        {"role": "system", "content": get_system_prompt()}
    ]
    
    speak("Hello! I'm your to-do list assistant. What would you like to do today?")
    
    while True:
        try:
            if args.text:
                user_input = input("\nYou: ")
                if user_input.lower() in ["quit", "exit", "bye"]:
                    speak("Goodbye!")
                    break
            else:
                input("\nPress Enter to start recording (3 seconds)...")
                audio_file = record_audio(duration=3)
                user_input = transcribe_audio(audio_file)
                
                if audio_file and os.path.exists(audio_file):
                    try:
                        os.remove(audio_file)
                    except:
                        pass
                    
                if not user_input:
                    print("Could not hear anything. Please try again.")
                    continue
                    
                print(f"You said: {user_input}")
                
                if user_input.lower().strip().replace(".", "") in ["quit", "exit", "bye"]:
                    speak("Goodbye!")
                    break
                    
            messages.append({"role": "user", "content": user_input})
            
            messages = chat_step(messages)
            
            # The last message should be the assistant's reply
            last_msg = messages[-1]
            if isinstance(last_msg, dict) and last_msg.get("role") == "assistant" and last_msg.get("content"):
                speak(last_msg["content"])
                
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"\nAn unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
