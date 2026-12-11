# Music Recognizer

A small Python CLI project that scans the `music/` folder, identifies each audio clip with Shazam, and prints:

- Song title
- Artist
- Shazam link (when available)
- YouTube video link (when available)

Recognized results are also saved to `results/results.json`.

## Requirements

- Python 3.11 or newer
- Internet connection
- macOS, Windows, or Linux

This project uses [ShazamIO](https://github.com/shazamio/ShazamIO), an asynchronous community library for Shazam's service. It is not an official Apple/Shazam SDK. Recognition and YouTube lookup require internet access and depend on the upstream services remaining available.

## 1. Put audio in the folder

Copy one or more audio clips into `music/`.

Supported extensions are configured in `src/config.py` (MP3, M4A, AAC, WAV, FLAC, OGG, OPUS, MP4, WEBM).

Shazam's current recognition flow uses a 12-second audio signature. A longer file can be used; ShazamIO creates the signature from the audio. Very short clips may not contain enough information to identify a track.

## 2. Create and activate a virtual environment

### macOS / Linux

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Run

```bash
python main.py
```

The program processes every supported audio file in `music/`. If no audio files are found, it explains what to do.

## 4. Results

- The terminal displays the recognized title, artist, and YouTube URL.
- A machine-readable copy is written to `results/results.json`.
- The original audio files are not changed or deleted.

## Troubleshooting

### `No match found`
Try a clearer clip with music audible, preferably at least 12 seconds long. Live recordings, remixes, sped-up/slowed-down edits, background noise, or very obscure tracks may not match.

### YouTube link is missing
Shazam may not return a video for every track. The program then tries a YouTube search using `yt-dlp`. If it still cannot find a result, the track information is saved and the YouTube field remains `null`.

### Network / rate-limit errors
Check your connection and try again later. Avoid repeatedly running recognition in a tight loop; upstream services can rate-limit requests.

### Unsupported audio file
Convert it to one of the supported formats listed above and put the converted file in `music/`.

## Project structure

```text
music_recognizer/
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
├── music/
│   └── .gitkeep
├── results/
│   └── .gitkeep
└── src/
    ├── __init__.py
    ├── config.py
    ├── recognizer.py
    ├── youtube.py
    └── output.py
```

## Notes

This is stage 1: local-folder audio recognition and YouTube-link lookup. It does not download the YouTube video or audio.
