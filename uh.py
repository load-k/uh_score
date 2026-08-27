import re
import time
import traceback

import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi

YTDLP_SOCKET_TIMEOUT = 15
RETRY_ATTEMPTS = 3
RETRY_BASE_DELAY = 1.0

FILLER_PATTERN = re.compile(r"\b(uh|um|ah|uhm)\b", re.IGNORECASE)
ID_PATTERN = re.compile(r"(?:v=|youtu\.be/|/shorts/|/embed/)([A-Za-z0-9_-]{11})")


def extract_video_id(raw: str) -> str | None:
    raw = raw.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", raw):
        return raw
    m = ID_PATTERN.search(raw)
    return m.group(1) if m else None


def with_retries(fn, *args):
    last_exc = None
    for attempt in range(RETRY_ATTEMPTS):
        try:
            return fn(*args)
        except Exception as e:
            last_exc = e
            if attempt < RETRY_ATTEMPTS - 1:
                delay = RETRY_BASE_DELAY * (2 ** attempt)
                print(f"retry {attempt + 1}/{RETRY_ATTEMPTS} in {delay}s ({type(e).__name__})")
                time.sleep(delay)
    raise last_exc


def fetch_info(video_id: str) -> dict:
    ydl_opts = {
        "extract_flat": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": YTDLP_SOCKET_TIMEOUT,
    }

    def _extract():
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            return ydl.extract_info(
                f"https://www.youtube.com/watch?v={video_id}", download=False)

    return with_retries(_extract)


def fetch_transcript(video_id: str) -> str:
    def _fetch():
        data = YouTubeTranscriptApi().fetch(
            video_id, languages=["en"]).to_raw_data()
        return " ".join(t["text"] for t in data)

    return with_retries(_fetch)


def score(video_id: str) -> float:
    info = fetch_info(video_id)
    duration_seconds = info.get("duration")
    if not duration_seconds:
        raise RuntimeError(f"no duration for {video_id}")
    duration_minutes = duration_seconds / 60.0

    full_text = fetch_transcript(video_id)
    filler_count = len(FILLER_PATTERN.findall(full_text))

    uhpm = round(filler_count / duration_minutes, 2) if duration_minutes > 0 else 0.0
    print(f"{filler_count} fillers / {round(duration_minutes, 2)} min = {uhpm} UhPM")
    return uhpm


def main():
    print("paste a YouTube link, Enter to score. Ctrl+C to quit.")
    while True:
        try:
            raw = input("\nlink> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not raw:
            continue
        video_id = extract_video_id(raw)
        if not video_id:
            print("ERROR: no video id in input")
            continue
        try:
            score(video_id)
        except Exception as e:
            traceback.print_exc()
            print(f"ERROR: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
