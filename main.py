"""Entry point for Music Recognizer."""

import asyncio
import logging

from src.config import MUSIC_DIR
from src.output import save_results
from src.recognizer import recognize_files


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s",
    )


async def main() -> int:
    configure_logging()
    MUSIC_DIR.mkdir(parents=True, exist_ok=True)

    audio_files = sorted(
        path for path in MUSIC_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in {
            ".mp3", ".m4a", ".aac", ".wav", ".flac",
            ".ogg", ".opus", ".mp4", ".webm",
        }
    )

    if not audio_files:
        print("No audio files found.")
        print(f"Put an audio file in: {MUSIC_DIR}")
        return 0

    results = await recognize_files(audio_files)
    output_path = save_results(results)

    print("\n" + "=" * 58)
    print("SUMMARY")
    print("=" * 58)

    for item in results:
        print(f"\nFile:   {item['file']}")
        if item["status"] == "matched":
            print(f"Song:   {item.get('title') or 'Unknown'}")
            print(f"Artist: {item.get('artist') or 'Unknown'}")
            print(f"YouTube: {item.get('youtube_url') or 'Not found'}")
            if item.get("shazam_url"):
                print(f"Shazam:  {item['shazam_url']}")
        else:
            print(f"Status: {item.get('message', 'Could not identify this audio.')}")

    print(f"\nFull results saved to: {output_path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(asyncio.run(main()))
    except KeyboardInterrupt:
        print("\nCancelled by user.")
        raise SystemExit(130)
