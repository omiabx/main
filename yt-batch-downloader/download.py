#!/usr/bin/env python3
"""Download every YouTube link listed in a text file using yt-dlp.

Usage:
    python download.py links.txt
    python download.py links.txt -o ~/Videos --audio
    python download.py links.txt --format "bestvideo[height<=1080]+bestaudio/best"
    python download.py links.txt -- --embed-subs   (extra yt-dlp options after --)

The text file has one link per line. Blank lines and lines starting with #
are skipped, so you can leave notes in it. Links that were already downloaded
are remembered in an archive file and skipped next time.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def read_links(path: Path) -> list[str]:
    links, seen = [], set()
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line not in seen:
            seen.add(line)
            links.append(line)
    return links


def find_ytdlp() -> list[str]:
    exe = shutil.which("yt-dlp")
    if exe:
        return [exe]
    try:
        import yt_dlp  # noqa: F401
        return [sys.executable, "-m", "yt_dlp"]
    except ImportError:
        sys.exit("yt-dlp not found. Install it with:  pip install -U yt-dlp")


def main() -> None:
    p = argparse.ArgumentParser(description="Download all YouTube links in a .txt file with yt-dlp.")
    p.add_argument("file", type=Path, help="text file with one link per line")
    p.add_argument("-o", "--output", type=Path, default=Path("downloads"),
                   help="folder to save into (default: ./downloads)")
    p.add_argument("--audio", action="store_true", help="download audio only, as mp3")
    p.add_argument("-f", "--format", help="yt-dlp format string (default: best quality, merged to mp4)")
    p.add_argument("--no-archive", action="store_true",
                   help="don't skip links that were downloaded before")
    argv = sys.argv[1:]
    extra: list[str] = []
    if "--" in argv:  # anything after -- goes straight to yt-dlp
        i = argv.index("--")
        argv, extra = argv[:i], argv[i + 1:]
    args = p.parse_args(argv)

    if not args.file.is_file():
        sys.exit(f"File not found: {args.file}")
    links = read_links(args.file)
    if not links:
        sys.exit(f"No links found in {args.file}")

    args.output.mkdir(parents=True, exist_ok=True)
    base = find_ytdlp() + [
        "-o", str(args.output / "%(title)s [%(id)s].%(ext)s"),
        "--ignore-errors",
    ]
    if not args.no_archive:
        base += ["--download-archive", str(args.output / "downloaded.txt")]
    if args.audio:
        base += ["-x", "--audio-format", "mp3"]
    elif args.format:
        base += ["-f", args.format]
    else:
        base += ["-f", "bv*+ba/b", "--merge-output-format", "mp4"]
    base += extra

    if not shutil.which("ffmpeg"):
        print("Note: ffmpeg not found. Merging video+audio and mp3 conversion need it.\n")

    failed = []
    for i, url in enumerate(links, 1):
        print(f"\n[{i}/{len(links)}] {url}")
        if subprocess.run(base + ["--", url]).returncode != 0:
            failed.append(url)

    print(f"\nDone. {len(links) - len(failed)} of {len(links)} succeeded. Files are in: {args.output.resolve()}")
    if failed:
        fail_file = args.output / "failed.txt"
        fail_file.write_text("\n".join(failed) + "\n", encoding="utf-8")
        print(f"{len(failed)} failed; they are listed in {fail_file} so you can retry with:")
        print(f"  python {Path(sys.argv[0]).name} {fail_file}")
        sys.exit(1)


if __name__ == "__main__":
    main()
