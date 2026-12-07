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
    ytt = YouTubeTranscriptApi()
    try:
        data = ytt.fetch(vid, languages=['en', 'hi', 'en-IN']).to_raw_data()
        return {"text": " ".join([x['text'] for x in data])}
    except Exception:
        try:
            t_list = ytt.list(vid)
            first_t = next(iter(t_list))
            data = first_t.fetch().to_raw_data()
            return {"text": " ".join([x['text'] for x in data])}
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Transcript blocked or unavailable: {str(e)}")

@app.get("/audio")
def audio(url: str):
    vid = get_vid(url)
    out = f"/tmp/{vid}.m4a"
    try:
        if not os.path.exists(out):
            ydl_opts = {
                'format': 'worstaudio[ext=m4a]/worstaudio',
                'outtmpl': out,
                'quiet': True,
                'extractor_args': {'youtube': {'player_client': ['ios', 'web_embedded']}}
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([f"https://www.youtube.com/watch?v={vid}"])
        return FileResponse(out, media_type="audio/mp4", filename=f"{vid}.m4a")
    except Exception as e:
        raise HTTPException(status_code=403, detail=f"YouTube blocked server audio download: {str(e)}")
