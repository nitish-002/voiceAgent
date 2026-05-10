import streamlit as st
import os
import main
import memory

st.set_page_config(page_title="Voice To-Do Agent", page_icon="🎤", layout="wide")

# Initialize session state for messages
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": main.get_system_prompt()}
    ]
    main.speak("Hello! I'm your to-do list assistant. What would you like to do today?")

# Custom Styling
st.markdown("""
<style>
.task-card {
    background-color: #262730;
    padding: 15px;
    border-radius: 10px;
    margin-bottom: 10px;
    border-left: 5px solid #ff4b4b;
    color: white;
}
.task-card.done {
    border-left: 5px solid #00cc66;
    opacity: 0.7;
}
.task-title {
    font-size: 18px;
    font-weight: bold;
    margin-bottom: 5px;
}
.task-meta {
    font-size: 14px;
    color: #b0b0b0;
}
</style>
""", unsafe_allow_html=True)

st.title("🎤 Voice-Enabled To-Do List")

# Create two columns
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.header("Voice Interaction")
    
    # Push to talk button
    if st.button("🎙️ Hold to Speak (3s)", use_container_width=True, type="primary"):
        with st.spinner("Recording..."):
            audio_file = main.record_audio(duration=3)
        
        if audio_file and os.path.exists(audio_file):
            with st.spinner("Transcribing..."):
                user_input = main.transcribe_audio(audio_file)
            
            try:
                os.remove(audio_file)
            except:
                pass
                
            if user_input:
                st.session_state.messages.append({"role": "user", "content": user_input})
                
                with st.spinner("Assistant is thinking and speaking..."):
                    st.session_state.messages = main.chat_step(st.session_state.messages)
                    
                    # Speak the last message
                    last_msg = st.session_state.messages[-1]
                    if isinstance(last_msg, dict) and last_msg.get("role") == "assistant" and last_msg.get("content"):
                        main.speak(last_msg["content"])
            else:
                st.warning("Could not hear anything. Please try again.")
    
    # Display chat history
    st.divider()
    # Filter messages to only show user and assistant
    display_messages = [m for m in st.session_state.messages if m.get("role") in ["user", "assistant"]]
    # Show the latest messages at the top
    for msg in reversed(display_messages):
        with st.chat_message(msg["role"]):
            st.write(msg.get("content", ""))

with col2:
    st.header("Current Tasks")
    
    tasks = memory.list_tasks()
    if not tasks:
        st.info("Your to-do list is empty. Try adding a task!")
    else:
        for task in tasks:
            status_icon = "✅" if task["done"] else "⏳"
            done_class = "done" if task["done"] else ""
            due = f" | Due: {task['due_date']}" if task["due_date"] else ""
            
            st.markdown(f"""
            <div class="task-card {done_class}">
                <div class="task-title">{status_icon} {task['title']}</div>
                <div class="task-meta">Priority: {task['priority'].upper()}{due}</div>
            </div>
            """, unsafe_allow_html=True)
