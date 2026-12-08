# Public Media Downloader

A Python command-line tool for downloading media you own or have permission to save. It uses yt-dlp to resolve supported public URLs and FFmpeg to merge video streams or extract M4A audio. It works interactively or takes several links in one command.

## Requirements

- Python 3.11 or later.
- FFmpeg and FFprobe available on `PATH`.
- A public link supported by [yt-dlp](https://github.com/yt-dlp/yt-dlp). Site support can change over time.

## Install

Download or clone this repository, then open a terminal in its folder. Install both FFmpeg executables from a package linked on the [FFmpeg download page](https://ffmpeg.org/download.html). On Windows, add the extracted `bin` folder to `PATH` and reopen PowerShell. Verify the installation with `ffmpeg -version` and `ffprobe -version`.

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe media_download.py --help
```

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python media_download.py --help
```

## Download media

In the examples below, `python` means the Python executable from the virtual environment. Replace the example URLs with public media you have permission to save.

```sh
# Open an interactive prompt. Enter q to exit.
python media_download.py audio
python media_download.py video

# Save an M4A in the music/ directory.
python media_download.py audio "https://example.org/my-media.mp4"

# Process two videos and choose the output directory.
python media_download.py video --output "./clips" "https://example.org/clip1.mp4" "https://example.org/clip2.mp4"
```

Quote URLs, especially when they contain `&`. Batch mode attempts the remaining URLs after a failed download and returns a nonzero status if any failed.

| Mode | Default directory | Output |
| --- | --- | --- |
| `audio` | `music/` | M4A. Uses track and artist metadata when available, and recognizes titles written as `Artist《Track》`. |
| `video` | `video_downloads/` | MP4 when separate streams are merged. A single source file may retain its container. |

Both modes append the media ID to the filename and protect existing files from overwrite. The tool normalizes Douyin links containing a numeric `modal_id` and strips playlist context from individual YouTube watch links. It expects individual media links.

## Troubleshooting

- **FFmpeg or FFprobe missing:** Check that both commands work from the same terminal you use to run Python.
- **Unsupported URL or extraction error:** Update with `python -m pip install --upgrade -r requirements.txt` and try a direct link to the individual media. Some sites require additional dependencies described in [yt-dlp’s documentation](https://github.com/yt-dlp/yt-dlp#dependencies).
- **A page requires login or restricts the download:** Use the platform’s official download or export feature.
- **Output directory is unwritable:** Pass `--output` with a directory you own.

## Privacy and responsible use

The project accepts public media links and uses default certificate verification. It requires zero account cookies or other credentials. Keep downloads local and use only content you have permission to save. The [MIT License](LICENSE) covers this repository’s code and documentation. The yt-dlp and FFmpeg dependencies and downloaded media have their own terms.
