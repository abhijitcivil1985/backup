
"""
This script processes an audio file by splitting it into smaller chunks, transcribing the audio chunks into text, and then analyzing the transcribed text to determine if it relates to a fire incident. If it does, it extracts key details and summarizes the event.
Functions:
    split_audio(audio_path, chunk_duration=60000):
        Splits the audio file into smaller chunks of specified duration.
        Args:
            audio_path (str): Path to the audio file.
            chunk_duration (int): Duration of each chunk in milliseconds. Default is 60000ms (1 minute).
        Returns:
            list: List of chunk file names.
    transcribe_audio_chunks(audio_path, model_name="base"):
        Transcribes each audio chunk and concatenates the results.
        Args:
            audio_path (str): Path to the audio file.
            model_name (str): Name of the Whisper model to use for transcription. Default is "base".
        Returns:
            str: Full transcription of the audio file.
Example usage:
    print("Transcription: ", full_transcription)
    llm = ChatOpenAI(api_key='your_api_key', model="gpt-4o-mini")
            "Analyze the following text and determine if it is related to a fire/smoke/powerline down/vegetation fire/Brush Fire/Air attack/outside fire incident. "
            "If it is, extract the key details about that, including a summary of the event and its location. "
    print("Summary: ", summary)
"""
import pydub
import whisper
import os
from pydub import AudioSegment
from langchain_openai import ChatOpenAI
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from datetime import datetime

# Print the current time
current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
print("Start Time: ", current_time)

# Split the audio file into smaller chunks
def split_audio(audio_path, chunk_duration=60000): # 60000ms = 1 minute
    audio = AudioSegment.from_file(audio_path)
    chunks = []
    start = 0
    end = chunk_duration
    i = 0
    while start < len(audio):
        chunk = audio[start:end]
        chunk_name = f"chunk_{i}.wav"
        chunk.export(chunk_name, format="wav")
        chunks.append(chunk_name)
        start += chunk_duration
        end += chunk_duration
        i += 1
    return chunks

# Transcribe each chunk and concatenate the results
def transcribe_audio_chunks(audio_path, model_name="base"):
    model = whisper.load_model(model_name)
    chunks = split_audio(audio_path)
    full_text = ""
    for chunk_file in chunks:
        audio = whisper.load_audio(chunk_file)
        if audio is None:
            raise ValueError(f"Failed to load audio chunk: {chunk_file}")
        result = model.transcribe(audio)
        full_text += result["text"] + " "
        os.remove(chunk_file)  # Remove the chunk file after transcription
    return full_text

# Example usage
audio_file_path = os.getcwd()+"\\EEI_Predictive_Analytics_mixdown.mp3"
full_transcription = transcribe_audio_chunks(audio_file_path)
print(" Transcribe : ", full_transcription)
current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
print("Time after trnascribe : ", current_time)

llm =  ChatOpenAI(api_key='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',
             model="gpt-4o-mini")


# Define a prompt for summarization
prompt_template = PromptTemplate(
    input_variables=["text"],
    template=(
        "Analyze the following text and determine if it is related to a fire/smoke/powerline down/vegetation fire/Brush Fire/Air attck/outside fire incident. "
        "If it is, extract the key details about that , including a summary of the event and its location. "
        "Return the result in the JSON format:\n\n"
        "{{'summary': 'Concise summary of the fire incident.', 'location': 'Extracted location of the incident.'}}\n\n"
        "If the text is not related to a fire incident, return 'Not related to fire incidents.'\n\n"
        "Text: {text}"
    )
)

# Create an LLM chain for summarization
chain = LLMChain(llm=llm, prompt=prompt_template)

# Summarize the text

summary = chain.run(full_transcription)

# Print the summary
print("Summary : ", summary)
current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
print("End time  : ", current_time)