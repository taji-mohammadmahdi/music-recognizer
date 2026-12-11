"""Resolve a YouTube video URL for a recognized track."""

import asyncio
import logging
from typing import Optional

from yt_dlp import YoutubeDL

logger = logging.getLogger(__name__)


def _read_field(obj, name, default=None):
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def _search_youtube(query: str) -> Optional[str]:
    """Return the first YouTube search result URL without downloading media."""
    options = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "extract_flat": True,
        "noplaylist": True,
    }

    try:
        with YoutubeDL(options) as ydl:
            data = ydl.extract_info(f"ytsearch1:{query}", download=False)

        entries = (data or {}).get("entries") or []
        if not entries:
            return None

        first = entries[0]
        webpage_url = first.get("webpage_url")
        if webpage_url:
            return webpage_url

        video_id = first.get("id")
        if video_id:
            return f"https://www.youtube.com/watch?v={video_id}"

        url = first.get("url")
        if isinstance(url, str) and url.startswith("https://"):
            return url

    except Exception as exc:
        logger.warning("YouTube search failed: %s", exc)

    return None


async def get_youtube_url(shazam, track) -> Optional[str]:
    """Prefer Shazam's associated video; otherwise search YouTube by title."""
    youtube_link = _read_field(track, "youtube_link")

    if youtube_link:
        try:
            video = await shazam.get_youtube_data(link=youtube_link)
            uri = _read_field(video, "uri")
            if uri:
                return uri
        except Exception as exc:
            logger.warning("Shazam YouTube lookup failed: %s", exc)

    title = _read_field(track, "title") or ""
    artist = _read_field(track, "subtitle") or ""
    query = " ".join(part for part in (artist, title) if part).strip()
    if not query:
        return None

    # yt-dlp is synchronous; move the network lookup off the asyncio loop.
    return await asyncio.to_thread(_search_youtube, query)
