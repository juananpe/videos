#!/usr/bin/env python3
"""
Minimal script to download auto-generated captions from a YouTube video.
Usage: python download_captions.py <youtube_url>
"""

import sys
from yt_dlp import YoutubeDL

def download_autocaptions(url):
    """Download auto-generated captions from YouTube video."""
    ydl_opts = {
        # Write subtitles (and automatic subtitles) and skip the video download
        'writesubtitles': True,
        'writeautomaticsub': True,
        'subtitleslangs': ['es'],
        'skip_download': True,

        # Prefer SRT and ask yt-dlp to convert subtitles to SRT after download
        # This mirrors: --sub-format srt --convert-subs srt
        'subtitlesformat': 'srt',
        'convertsubs': 'srt',  # fallback key name for conversion
        'convert_subs': 'srt', # extra fallback (some APIs accept underscores)

        # Choose an explicit output name for subtitles
        'outtmpl': 'subtitle.%(ext)s',

        'quiet': False,
    }
    
    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python download_captions.py <youtube_url>")
        sys.exit(1)
    
    video_url = sys.argv[1] if len(sys.argv) > 1 else "https://youtu.be/tYqehyG2K38"
    download_autocaptions(video_url)
