"""Acquire only approved five-minute visual samples. No credentials or cookies."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
MANIFEST = ROOT / "data/samples.json"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def approved(row, bootstrap=False):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", row["id"]):
        raise ValueError("Invalid sample id")
    url = urlsplit(row["url"])
    if url.scheme != "https" or url.hostname not in (
        "www.youtube.com", "youtube.com", "youtu.be", "nptel.ac.in", "www.nptel.ac.in"
    ):
        raise ValueError("Unapproved source host")
    if row["license"] not in ("CC BY-SA", "CC BY-NC-SA") or not row["license_evidence"].startswith("https://"):
        raise ValueError("Missing explicit license evidence")
    if not row["attribution"].strip() or (not bootstrap and row["board_verified"] is not True):
        raise ValueError("Review the attribution and footage first")
    if type(row["start"]) is not int or row["start"] < 0 or row["end"] != row["start"] + 300:
        raise ValueError("Exactly 300 seconds required")


def verify(path, expected):
    if not re.fullmatch("[0-9a-f]{64}", expected) or digest(path) != expected:
        raise ValueError(f"Checksum mismatch for {path.name}")
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=duration", "-of", "csv=p=0", str(path)
    ], text=True)
    if not 299.9 <= float(result.strip()) <= 300.1:
        raise ValueError("Unexpected clip length")


def credit(dest, row):
    note = dest.with_suffix(".NOTICE.txt")
    line = " | ".join([row["attribution"], row["license"], row["url"],
                       f"Visual extract {row['start']}-{row['end']} s"]) + "\n"
    if not note.exists() or note.read_text(encoding="utf-8") != line:
        note.write_text(line, encoding="utf-8")


def fetch(row, bootstrap=False):
    approved(row, bootstrap)
    dest = RAW / (row["id"] + ".mp4")
    expected = row.get("sha256")
    if not expected and not bootstrap:
        raise ValueError("Unpinned clip. Review an explicit --bootstrap run first.")
    if dest.exists():
        if not expected:
            raise ValueError("Existing clip has no trusted digest")
        verify(dest, expected)
        credit(dest, row)
        return expected
    RAW.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=RAW) as temp:
        out = Path(temp) / "section.mp4"
        # Request a time range from the extractor. Never fall back to a whole video.
        subprocess.run([
            sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-playlist",
            "--no-cache-dir", "--no-progress", "--no-part",
            "--downloader-args", "ffmpeg:-loglevel error",
            "--downloader", "ffmpeg", "--force-keyframes-at-cuts",
            "--download-sections", f"*{row['start']}-{row['end']}",
            "-f", row.get("format", "bestvideo[ext=mp4][height<=720]/best[ext=mp4][height<=720]"),
            "-o", str(out), "--", row["url"]
        ], check=True)
        # Strip audio and metadata. Pin the visual artifact used in the experiment.
        clip = Path(temp) / "visual.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(out), "-an", "-map_metadata",
                        "-1", "-map", "0:v:0", "-c:v", "copy", "-t", "300", str(clip)], check=True)
        checksum = expected or digest(clip)
        verify(clip, checksum)
        if dest.exists():
            raise FileExistsError("Concurrent download detected")
        clip.rename(dest)
        credit(dest, row)
        return checksum


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bootstrap", action="store_true",
                   help="For first acquisition only. Review and pin printed digests in samples.json.")
    args = p.parse_args()
    entries = json.loads(MANIFEST.read_text(encoding="utf-8"))["approved"]
    if not entries:
        sys.exit("No approved segments. No downloads attempted.")
    if len(entries) != 3 or len({r["id"] for r in entries}) != 3:
        sys.exit("Expected exactly three distinct approved clips")
    for row in entries:
        approved(row, args.bootstrap)
    if not all(shutil.which(t) for t in ("ffmpeg", "ffprobe")):
        sys.exit("Install ffmpeg and ffprobe on PATH")
    for row in entries:
        checksum = fetch(row, args.bootstrap)
        print(row["id"], checksum, "verified" if row.get("sha256") else "unverified first acquisition")


if __name__ == "__main__":
    main()
