from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from youtube_transcript_api import YouTubeTranscriptApi
import yt_dlp, os, re

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

def get_vid(url):
    m = re.search(r"(?:v=|youtu\.be/|live/|embed/)([a-zA-Z0-9_-]{11})", url)
    return m.group(1) if m else url

@app.get("/")
def home():
    return {"status": "JEE Lecture API is live"}

@app.get("/transcript")
def transcript(url: str):
    vid = get_vid(url)
    try:
        t = YouTubeTranscriptApi.get_transcript(vid, languages=['en', 'hi', 'en-IN'])
        return {"text": " ".join([x['text'] for x in t])}
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.get("/audio")
def audio(url: str):
    vid = get_vid(url)
    out = f"/tmp/{vid}.m4a"
    if not os.path.exists(out):
        ydl_opts = {'format': 'worstaudio[ext=m4a]/worstaudio', 'outtmpl': out, 'quiet': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([f"https://youtube.com{vid}"])
    return FileResponse(out, media_type="audio/mp4", filename=f"{vid}.m4a")
