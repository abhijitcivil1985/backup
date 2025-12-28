import asyncio
import json
from deepgram import Deepgram

# Replace with your Deepgram API Key
DEEPGRAM_API_KEY = "a10bc8d4d2ed0c2d56c92be6223d9a259febaa7a"
AUDIO_FILE_PATH = "C:/Users/abhij/Downloads/202410181420-430823-32738.mp3"  # Replace with your actual file

async def transcribe_audio():
    try:
        # Initialize Deepgram SDK
        deepgram = Deepgram(DEEPGRAM_API_KEY)
        
        # Read the audio file
        with open(AUDIO_FILE_PATH, "rb") as audio:
            audio_source = {"buffer": audio, "mimetype": "audio/mp3"}  # Change mimetype if needed

            # Transcription request
            response = await deepgram.transcription.prerecorded.create(
                audio_source,
                {
                    "model": "nova-2",  # Use Deepgram's latest model
                    "punctuate": True,  # Adds punctuation
                    "diarize": True,  # Speaker identification
                    "paragraphs": True,  # Groups text into paragraphs
                    "language": "en",  # Specify language
                },
            )

            # Extract and print the transcript
            transcript = response["results"]["channels"][0]["alternatives"][0]["transcript"]
            print("\nTranscription:\n", transcript)
            
            return transcript



    except Exception as e:
        print(f"Error: {e}")
asyncio.run(transcribe_audio())