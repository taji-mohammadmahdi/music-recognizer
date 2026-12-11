"""Resolve a YouTube video URL for a recognized track."""

import logging
from typing import Optional

from yt_dlp import YoutubeDL

logger = logging.getLogger(__name__)


def _search_youtube(query: str) -> Optional[str]:
    """Return the first YouTube search result URL without downloading media."""
    options = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "extract_flat": True,
        "default_search": "ytsearch1",
        "noplaylist": True,
    }
    try:
        with YoutubeDL(options) as ydl:
            data = ydl.extract_info(query, download=False)
        entries = (data or {}).get("entries") or []
        if not entries:
            return None

        first = entries[0]
        url = first.get("url") or first.get("webpage_url")
        if not url:
            video_id = first.get("id")
            if video_id:
                url = f"https://www.youtube.com/watch?v={video_id}"
        if url and url.startswith("http"):
            return url
        if url:
            return f"https://www.youtube.com/watch?v={url}"
    except Exception as exc:
        logger.warning("YouTube search failed: %s", exc)
    return None


async def get_youtube_url(shazam, track) -> Optional[str]:
    """Prefer Shazam's associated video; fall back to a YouTube search."""
    shazam_link = getattr(track, "youtube_link", None)

    if shazam_link:
        try:
            video = await shazam.get_youtube_data(link=shazam_link)
            uri = getattr(video, "uri", None)
            if uri:
                return uri
        except Exception as exc:
            logger.warning("Shazam YouTube lookup failed: %s", exc)

    title = getattr(track, "title", None) or ""
    artist = getattr(track, "subtitle", None) or ""
    query = " ".join(part for part in (artist, title) if part).strip()
    if not query:
        return None

    # yt-dlp's extractor is synchronous, so run it in a worker thread.
    import asyncio
    return await asyncio.to_thread(_search_youtube, f"ytsearch1:{query}")
