import requests
from pydub import AudioSegment
from pydub.playback import play


STREAM_URL = "https://broadcastify.cdnstream1.com/45286"
OUTPUT_FILE = "recorded_audio.mp3"

def record_audio(stream_url, output_file, duration=300):
    response = requests.get(stream_url, stream=True)
    audio_data = b""
    
    for chunk in response.iter_content(chunk_size=1024):
        audio_data += chunk
        if len(audio_data) > duration * 32000:  # Approximate size limit for MP3
            break

    with open(output_file, "wb") as f:
        f.write(audio_data)
    
    print(f"Recording saved: {output_file}")

# Record for ~5 minutes
record_audio(STREAM_URL, OUTPUT_FILE)