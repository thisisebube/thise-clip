import google.generativeai as genai
import os
import json
import subprocess
import re


def extract_audio_transcript(video_path: str) -> str:
    """Extract audio from video and transcribe using Gemini."""
    audio_path = video_path.replace(".mp4", "_audio.mp3")

    # Extract audio with ffmpeg
    subprocess.run([
        "ffmpeg", "-i", video_path,
        "-vn", "-acodec", "mp3",
        "-ar", "16000", "-ac", "1",
        audio_path, "-y", "-loglevel", "quiet"
    ], check=True)

    return audio_path


def analyze_video_for_clips(video_path: str, api_key: str, num_clips: int = 3, clip_duration: int = 60) -> list[dict]:
    """
    Use Gemini to analyze the video and identify the best clip segments.
    Returns a list of clip dicts: [{start, end, title, score, hook}, ...]
    """
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-pro-latest")

    # Upload the video file to Gemini Files API
    print("Uploading video to Gemini...")
    video_file = genai.upload_file(video_path, mime_type="video/mp4")

    prompt = f"""
You are an expert short-form video editor. Analyze this video and identify the {num_clips} most engaging segments 
that would perform well as standalone short clips on TikTok, YouTube Shorts, or Instagram Reels.

For each clip, provide:
1. Start time (in seconds)
2. End time (in seconds) — aim for clips around {clip_duration} seconds, never more than 90 seconds
3. A punchy title (under 10 words)
4. A virality score (1-10) with brief reasoning
5. A hook (the first sentence a viewer would hear, explaining why it grabs attention)

Rules:
- Each clip must be self-contained and make sense without context
- Prioritize moments with: strong opinions, surprising facts, emotional peaks, actionable advice, or humor
- Do NOT overlap clips
- Return ONLY valid JSON, no markdown, no explanation

Format:
[
  {{
    "start": 12,
    "end": 74,
    "title": "Why Most People Fail at X",
    "score": 8.5,
    "hook": "This moment grabs attention because the speaker makes a bold, counterintuitive claim."
  }}
]
"""

    response = model.generate_content([video_file, prompt])
    raw = response.text.strip()

    # Strip markdown code fences if present
    raw = re.sub(r"```json|```", "", raw).strip()

    clips = json.loads(raw)
    return clips
