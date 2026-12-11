"""Shazam-based recognition workflow."""

import logging
from pathlib import Path
from typing import Any

from shazamio import Shazam

from src.youtube import get_youtube_url

logger = logging.getLogger(__name__)


def _safe_attr(obj: Any, name: str):
    return getattr(obj, name, None) if obj is not None else None


async def recognize_files(audio_files: list[Path]) -> list[dict]:
    """Recognize each supplied audio file and return JSON-safe dictionaries."""
    results: list[dict] = []

    async with Shazam() as shazam:
        for index, audio_path in enumerate(audio_files, start=1):
            print(f"\n[{index}/{len(audio_files)}] Recognizing: {audio_path.name}")

            try:
                response = await shazam.recognize(str(audio_path))
                track = _safe_attr(response, "track")

                if track is None:
                    results.append({
                        "file": audio_path.name,
                        "status": "not_found",
                        "message": "Shazam did not identify this audio.",
                    })
                    print("No match found.")
                    continue

                title = _safe_attr(track, "title")
                artist = _safe_attr(track, "subtitle")
                print(f"Match: {artist or 'Unknown artist'} - {title or 'Unknown title'}")
                print("Looking for YouTube link...")

                youtube_url = await get_youtube_url(shazam, track)

                images = _safe_attr(track, "images")
                cover = _safe_attr(images, "coverart")
                shazam_url = _safe_attr(track, "shazam_url")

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
