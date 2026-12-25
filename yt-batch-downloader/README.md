# YouTube batch downloader

Downloads every link in a text file using [yt-dlp](https://github.com/yt-dlp/yt-dlp).

## Setup

```bash
pip install -U yt-dlp
```

Also install:

- [ffmpeg](https://ffmpeg.org/download.html): needed to merge best-quality video with audio, and for mp3.
- [Deno](https://deno.com/): yt-dlp now uses it for YouTube. Without it you get a warning and some formats may be missing.

## Use

Put one link per line in `links.txt` (blank lines and `#` comments are ignored), then:

```bash
python download.py links.txt
```

Options:

- `-o FOLDER` – where to save (default `./downloads`)
- `--audio` – audio only, as mp3
- `-f FORMAT` – custom yt-dlp format, e.g. `-f "bv*[height<=720]+ba/b"`
- `--no-archive` – re-download links that were already done
- `-- ...` – anything after `--` goes straight to yt-dlp, e.g. `-- --embed-subs`

Already-downloaded videos are recorded in `downloads/downloaded.txt` and skipped next run.
Any links that fail are written to `downloads/failed.txt` so you can rerun just those.
