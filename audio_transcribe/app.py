import gradio as gr
from datetime import datetime
from pydub import AudioSegment
import os

os.makedirs("recordings", exist_ok=True)

def save_audio(audio):
    if audio is None:
        return "No audio received."
    input_path = audio  # gradio gives temp file path
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_mp3 = f"recordings/recording_{timestamp}.mp3"

    # Convert to MP3
    AudioSegment.from_file(input_path).export(output_mp3, format="mp3")
    return f"✅ Saved as {output_mp3}"

with gr.Blocks() as demo:
    gr.Markdown("# 🎙️ Voice Recorder\nRecord your speech and save as MP3.")
    audio_input = gr.Audio(sources=["microphone"], type="filepath", label="Record your voice")
    btn = gr.Button("Save as MP3")
    output = gr.Textbox(label="Status")
    btn.click(fn=save_audio, inputs=audio_input, outputs=output)

demo.launch(server_name="0.0.0.0", server_port=7860, share=True)
