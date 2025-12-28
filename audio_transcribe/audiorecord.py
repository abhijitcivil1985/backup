import subprocess
import time
from datetime import datetime
import os

CHUNK_DURATION_MINUTES = 15
AUDIO_SOURCE = "https://www.broadcastify.com/webPlayer/45286"  # or "VB-Audio Cable"
OUTPUT_DIR = "recordings"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def get_timestamped_filename():
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    return os.path.join(OUTPUT_DIR, f"recording_{timestamp}.mp3")

def record_audio_chunk():
    output_file = get_timestamped_filename()
    duration_sec = CHUNK_DURATION_MINUTES * 60

    command = [
        "ffmpeg",
        "-y",  # Overwrite if exists
        "-f", "dshow",
        "-i", f"audio={AUDIO_SOURCE}",
        "-t", str(duration_sec),
        "-acodec", "libmp3lame",
        output_file
    ]

    print(f"[{datetime.now()}] Recording to {output_file}")
    subprocess.run(command)

def continuous_recording():
    try:
        while True:
            record_audio_chunk()
    except KeyboardInterrupt:
        print("Stopped by user.")

# Run it
print("▶️ Start the stream in your browser and let this script run in the background...")
continuous_recording()
