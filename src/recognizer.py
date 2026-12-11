"""Shazam-based recognition workflow.

ShazamIO can expose its recognition payload as nested dictionaries. We support
that payload directly and also use ShazamIO's serializer when it is available
so derived fields such as the YouTube link can be populated.
"""

import logging
from pathlib import Path
from typing import Any

from shazamio import Shazam

from src.youtube import get_youtube_url

logger = logging.getLogger(__name__)


def read_field(obj: Any, name: str, default=None):
    """Read a field from either a dict-like payload or an object/model."""
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def extract_track(response: Any):
    """Return the normalized track if possible, otherwise the raw track dict."""
    try:
        from shazamio import Serialize

        normalized = Serialize.full_track(response)
        track = read_field(normalized, "track")
        if track:
            return track
    except Exception:
        # Some ShazamIO builds return plain dictionaries without the serializer.
        pass

    return read_field(response, "track")


async def recognize_files(audio_files: list[Path]) -> list[dict]:
    """Recognize each supplied audio file and return JSON-safe dictionaries."""
    results: list[dict] = []

    async with Shazam() as shazam:
        for index, audio_path in enumerate(audio_files, start=1):
            print(f"\n[{index}/{len(audio_files)}] Recognizing: {audio_path.name}")

            try:
                response = await shazam.recognize(str(audio_path))
                raw_track = read_field(response, "track")
                track = extract_track(response)

                if not track:
                    results.append({
                        "file": audio_path.name,
                        "status": "not_found",
                        "message": "Shazam did not identify this audio.",
                    })
                    print("No match found.")
                    continue

                title = read_field(track, "title") or read_field(raw_track, "title")
                artist = read_field(track, "subtitle") or read_field(raw_track, "subtitle")
                print(f"Match: {artist or 'Unknown artist'} - {title or 'Unknown title'}")
                print("Looking for YouTube link...")

                youtube_url = await get_youtube_url(shazam, track)
                if not youtube_url and raw_track is not track:
                    youtube_url = await get_youtube_url(shazam, raw_track)

                images = read_field(raw_track, "images", {}) or {}
                cover = (
                    read_field(track, "photo_url")
                    or read_field(images, "coverart")
                )
                share = read_field(raw_track, "share", {}) or {}
                shazam_url = (
                    read_field(track, "shazam_url")
                    or read_field(raw_track, "url")
                    or read_field(share, "href")
                )

                results.append({
                    "file": audio_path.name,
                    "status": "matched",
                    "title": title,
                    "artist": artist,
                    "shazam_url": shazam_url,
                    "youtube_url": youtube_url,
                    "cover_art_url": cover,
                })

            except Exception as exc:
                logger.exception("Recognition failed for %s", audio_path.name)
                results.append({
                    "file": audio_path.name,
                    "status": "error",
                    "message": f"{type(exc).__name__}: {exc}",
                })

    return results
