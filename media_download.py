"""Download authorized public media with yt-dlp and FFmpeg."""
from __future__ import annotations

import argparse
import re
from pathlib import Path
from shutil import which
from urllib.parse import parse_qs, urlencode, urlsplit

import yt_dlp
from yt_dlp.postprocessor.common import PostProcessor
from yt_dlp.utils import DownloadError


def normalize_url(raw_url: str) -> str:
    url = raw_url.strip()
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise ValueError("Enter a full HTTP or HTTPS media URL.")
    if parts.username is not None or parts.password is not None:
        raise ValueError("Use a public URL without embedded credentials.")

    query = parse_qs(parts.query)
    host = parts.hostname.lower()
    if host in {"douyin.com", "www.douyin.com"}:
        video_id = query.get("modal_id", [""])[0]
        if video_id.isascii() and video_id.isdecimal():
            return f"https://www.douyin.com/video/{video_id}"

    if host in {"youtube.com", "www.youtube.com", "m.youtube.com"} and parts.path == "/watch":
        video_id = query.get("v", [""])[0]
        if video_id and "list" in query:
            return "https://www.youtube.com/watch?" + urlencode({"v": video_id})
    return url


def clean_title(value: str) -> str:
    value = re.sub(r"#\S+", "", value)
    value = re.sub(r"\b(?:1080p|4k|hq|hd|60fps|mv)\b", "", value, flags=re.I)
    return " ".join(value.split()).strip(" -–—")


class AudioTitle(PostProcessor):
    def run(self, information):
        raw_title = str(information.get("title") or "Audio")
        track = clean_title(str(information.get("track") or ""))
        artist = clean_title(str(information.get("artist") or information.get("creator") or ""))
        if not track:
            match = re.search(r"(.*?)《([^》]+)》(.*)", raw_title)
            if match:
                track = clean_title(match[2])
                if not artist:
                    artist = clean_title(match[1]) or clean_title(match[3])
        title = track or clean_title(raw_title) or "Audio"
        information["display_title"] = f"{title} - {artist}" if track and artist else title
        return [], information


def download_urls(mode: str, output: Path, urls: list[str]) -> int:
    output.mkdir(parents=True, exist_ok=True)
    title_field = "display_title" if mode == "audio" else "title"
    options = {
        "format": "bestaudio/best" if mode == "audio" else "bestvideo+bestaudio/best",
        "noplaylist": True,
        "overwrites": False,
        "windowsfilenames": True,
        "outtmpl": str(output / f"%({title_field}).120B [%(id)s].%(ext)s"),
    }
    if mode == "audio":
        options["postprocessors"] = [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "m4a",
            "preferredquality": "192",
        }]
    else:
        options["merge_output_format"] = "mp4"

    failed = False
    with yt_dlp.YoutubeDL(options) as downloader:
        if mode == "audio":
            downloader.add_post_processor(AudioTitle(), when="pre_process")
        for raw_url in urls:
            try:
                if downloader.download([normalize_url(raw_url)]) != 0:
                    failed = True
            except ValueError as error:
                print(f"Invalid link: {error}")
                failed = True
            except DownloadError:
                print("Download failed. See the yt-dlp error above.")
                failed = True
    return int(failed)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("audio", "video"))
    parser.add_argument("urls", nargs="*", help="One or more public media URLs")
    parser.add_argument("-o", "--output", type=Path, help="Output directory")
    args = parser.parse_intermixed_args()
    if not which("ffmpeg") or not which("ffprobe"):
        parser.error("Install FFmpeg and FFprobe and add both to PATH.")
    output = args.output or Path("music" if args.mode == "audio" else "video_downloads")
    output = output.expanduser().resolve()
    print(f"Output directory: {output}")
    if args.urls:
        return download_urls(args.mode, output, args.urls)

    result = 0
    try:
        while True:
            entry = input("Media URL (q to quit): ").strip()
            if entry.lower() == "q":
                break
            if entry:
                result |= download_urls(args.mode, output, [entry])
    except (EOFError, KeyboardInterrupt):
        print()
    return result


if __name__ == "__main__":
    raise SystemExit(main())
