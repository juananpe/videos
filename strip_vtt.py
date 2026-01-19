#!/usr/bin/env python3
"""
Strip timestamps and cues from WebVTT (.vtt) files and write plain text.

Usage:
  python strip_vtt.py file.vtt
  python strip_vtt.py file.vtt -o file.txt
  python strip_vtt.py -d /path/to/dir    # process all .vtt files in dir
  python strip_vtt.py                 # process all .vtt files in current dir
"""

import argparse
import html
import os
import re
from pathlib import Path

TIMESTAMP_RE = re.compile(r"\d{1,2}:\d{2}(:\d{2})?[\.,]\d{3}.*-->")


def strip_vtt_content(text: str) -> str:
    out_lines = []
    for line in text.splitlines():
        s = line.strip()
        # skip header and cue identifiers
        if not s or s.upper() == "WEBVTT" or s.startswith("NOTE"):
            # Preserve blank lines as paragraph separators
            if out_lines and out_lines[-1] != "":
                out_lines.append("")
            continue
        # skip timestamp lines (look for --> and a timestamp pattern)
        if "-->" in s and re.search(r"\d", s):
            continue
        # skip numeric cue index lines
        if s.isdigit():
            continue
        # Remove simple HTML tags and unescape entities
        s = re.sub(r"<[^>]+>", "", s)
        s = html.unescape(s)
        out_lines.append(s)

    # compress multiple blank lines to single blank lines and strip leading/trailing
    final_lines = []
    prev_blank = True
    for L in out_lines:
        if not L:
            if not prev_blank:
                final_lines.append("")
            prev_blank = True
        else:
            final_lines.append(L)
            prev_blank = False

    return "\n".join(final_lines).strip() + "\n"


def strip_vtt_file(path: Path, out: Path | None = None, overwrite: bool = False):
    if out is None:
        out = path.with_suffix(".txt")
    if out.exists() and not overwrite:
        raise FileExistsError(f"Output file {out} already exists. Use --overwrite to replace it.")

    text = path.read_text(encoding="utf-8")
    stripped = strip_vtt_content(text)
    out.write_text(stripped, encoding="utf-8")
    print(f"Wrote plain text to: {out}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("paths", nargs="*", help="One or more .vtt files to process (default: all .vtt in cwd)")
    p.add_argument("-d", "--dir", help="Process all .vtt files in directory")
    p.add_argument("-o", "--out", help="Output file (only valid when processing a single input file)")
    p.add_argument("--overwrite", action="store_true", help="Overwrite existing output files")

    args = p.parse_args()

    files = []
    if args.dir:
        files = sorted(Path(args.dir).glob("*.vtt"))
    elif args.paths:
        for pth in args.paths:
            files.append(Path(pth))
    else:
        files = sorted(Path('.').glob("*.vtt"))

    if not files:
        print("No .vtt files found to process.")
        return

    if args.out and len(files) != 1:
        p.error("--out can only be used when processing a single input file")

    for f in files:
        if not f.exists():
            print(f"Skipping missing file: {f}")
            continue
        try:
            out = Path(args.out) if args.out else None
            strip_vtt_file(f, out=out, overwrite=args.overwrite)
        except Exception as e:
            print(f"Error processing {f}: {e}")


if __name__ == '__main__':
    main()
