from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

import whisper
import google.generativeai as genai

from transformers import pipeline

import tempfile
import shutil
import os

os.environ["PATH"] += os.pathsep + r"D:\ffmpeg-8.1.1-essentials_build\ffmpeg-8.1.1-essentials_build\bin"

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")


genai.configure(api_key=api_key)
# for model in genai.list_models():
#     print(model.name)
gemini_model = genai.GenerativeModel("gemini-flash-lite-latest")

print("Loading whisper...")

whisper_model = whisper.load_model("base")

print("Whisper loaded")

print("Loading sentiment model...")

sentiment_pipeline = pipeline("sentiment-analysis")

print("Sentiment model loaded")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/voice-chat")
async def voice_chat(audio: UploadFile = File(...)):
    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".wav"
    ) as temp_audio:
        
        shutil.copyfileobj(audio.file, temp_audio)

        temp_audio_path = temp_audio.name
    
    result = whisper_model.transcribe(
        temp_audio_path
    )

    transcript = result["text"]

    print("Transcript:", transcript)

    sentiment_result = sentiment_pipeline(
        transcript
    )

    sentiment = sentiment_result[0]["label"]

    score = sentiment_result[0]["score"]

    print("Sentiment:", sentiment)

    prompt = f"""
    You are a helpful AI voice assistant.

    User said:
    {transcript}

    User sentiment:
    {sentiment}

    Give short conversational replies.

    If user seems sad,
    be comforting.

    If user seems happy,
    be energetic.
    """

    response = gemini_model.generate_content(
        prompt
    )

    ai_reply = response.text

    os.remove(temp_audio_path)

    return {
        "transcript": transcript,
        "sentiment": sentiment,
        "score": score,
        "reply": ai_reply
    }
