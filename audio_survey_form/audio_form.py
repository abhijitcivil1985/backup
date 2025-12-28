import streamlit as st
from audio_recorder_streamlit import audio_recorder as st_audiorecorder
from gtts import gTTS
import openai
import os
import datetime
from io import BytesIO

# Set OpenAI API Key
openai.api_key = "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"  # Replace with your key

# Title and description
st.title("Audio Survey Form with LLM and Question Playback")
st.write("Listen to each question and record your audio response.")

# Survey questions
questions = [
    "What is your name?",
    "How satisfied are you with our service?",
    "What improvements would you like to see?"
    
]

# Directory setup
output_dir = "C:\\audio_responses"
os.makedirs(output_dir, exist_ok=True)

# Generate and play question audio
def play_question(question, idx):
    """Generates audio from text and plays it."""
    question_audio_file = f"{output_dir}/question_{idx}.mp3"
    
    if not os.path.exists(question_audio_file):
        tts = gTTS(text=question, lang="en")
        tts.save(question_audio_file)
    
    st.audio(question_audio_file)

responses = {}

# Iterate over each question
for idx, question in enumerate(questions, start=1):
    st.subheader(f"Question {idx}")
    
    # Play the question as audio
    play_question(question, idx)
    
    # Record the user's response
    audio_data = st_audiorecorder(key=f"audio_{idx}")
    
    if audio_data is not None:
        # Save the response as a WAV file
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        audio_file = f"{output_dir}/response_{idx}_{timestamp}.wav"

        with open(audio_file, "wb") as f:
            f.write(audio_data)

        st.success(f"Response saved: {audio_file}")

        # Transcribe audio with OpenAI Whisper
        with open(audio_file, "rb") as audio_file_obj:
            transcript = openai.Audio.transcribe("whisper-1", audio_file_obj)
        
        responses[question] = transcript["text"]
        st.write(f"**Transcription:** {transcript['text']}")

        # LLM analysis of the response
        analysis_prompt = (
            f"Analyze the following survey response:\n\n"
            f"Question: {question}\n"
            f"Response: {transcript['text']}\n\n"
            f"Provide a brief summary and detect sentiment (positive, negative, or neutral)."
        )

        llm_response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a helpful assistant analyzing survey responses."},
                {"role": "user", "content": analysis_prompt}
            ]
        )

        analysis = llm_response['choices'][0]['message']['content']
        st.write(f"**Analysis:** {analysis}")

# Display all responses
if responses:
    st.write("\n### Final Responses:")
    for q, answer in responses.items():
        st.write(f"**{q}**: {answer}")
