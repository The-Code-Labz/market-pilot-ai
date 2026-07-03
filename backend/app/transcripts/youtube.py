import re
import json
from typing import List, Optional
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound


def extract_video_id(url: str) -> str:
    """Extract YouTube video ID from various URL formats."""
    if len(url) == 11 and re.match(r"^[A-Za-z0-9_-]{11}$", url):
        return url
    patterns = [
        r"(?:v=|\/)([A-Za-z0-9_-]{11})",
        r"(?:embed\/)([A-Za-z0-9_-]{11})",
        r"(?:youtu\.be\/)([A-Za-z0-9_-]{11})",
        r"(?:shorts\/)([A-Za-z0-9_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    raise ValueError(f"Could not extract YouTube video ID from: {url}")


def fetch_transcript(video_id: str, language: str = "en") -> tuple[str, Optional[str]]:
    """Fetch transcript text and detected language."""
    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        try:
            transcript = transcript_list.find_transcript([language])
        except NoTranscriptFound:
            transcript = transcript_list.find_transcript(["en"])
        data = transcript.fetch()
        text = " ".join([seg["text"] for seg in data])
        return text, transcript.language_code
    except (TranscriptsDisabled, NoTranscriptFound) as e:
        raise ValueError(f"Transcript unavailable for {video_id}: {e}")


def simple_summarize(text: str, max_sentences: int = 5) -> tuple[str, List[str]]:
    """Lightweight extractive summary. Replace with LLM call later."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 20]
    summary_sentences = sentences[:max_sentences]
    summary = " ".join(summary_sentences) if summary_sentences else text[:500]

    takeaways = []
    keywords = ["strategy", "pattern", "support", "resistance", "breakout", "trend", "volume", "entry", "exit", "stop loss", "risk", "reward", "moving average", "rsi", "macd"]
    lowered = text.lower()
    for kw in keywords:
        if kw in lowered:
            # find a sentence containing the keyword
            for s in sentences:
                if kw in s.lower():
                    takeaways.append(s[:180] + ("..." if len(s) > 180 else ""))
                    break
    if not takeaways:
        takeaways = summary_sentences[:3]
    return summary, list(dict.fromkeys(takeaways))[:6]


def extract_tickers(text: str) -> List[str]:
    """Crude ticker extraction. TODO: use NLP/NER."""
    # look for $TICKER or standalone 1-5 char all-caps tokens
    tickers = set()
    for match in re.finditer(r"\$([A-Z]{1,5})", text):
        tickers.add(match.group(1))
    for match in re.finditer(r"\b([A-Z]{2,5})\b", text):
        candidate = match.group(1)
        if candidate not in {"I", "IT", "AI", "ETF", "THE", "FOR", "AND", "BUT", "USD", "CEO", "IPO"}:
            tickers.add(candidate)
    return sorted(list(tickers))
