#!/usr/bin/env python3
"""
Script to download specific clips from YouTube videos
Usage: python download_clips.py input.json
"""

import json
import subprocess
import sys
from pathlib import Path


def get_video_urls(youtube_url):
    """Get video and audio URLs using yt-dlp"""
    try:
        result = subprocess.run(
            ['yt-dlp', '--print', 'urls', youtube_url],
            capture_output=True,
            text=True,
            check=True
        )
        urls = result.stdout.strip().split('\n')
        
        if len(urls) >= 2:
            return urls[0], urls[1]  # video_url, audio_url
        elif len(urls) == 1:
            # Single URL (older format or merged stream)
            return urls[0], None
        else:
            raise ValueError("No URLs returned from yt-dlp")
            
    except subprocess.CalledProcessError as e:
        print(f"Error running yt-dlp: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error getting URLs: {e}")
        sys.exit(1)


def download_clip(video_url, audio_url, start_time, duration, output_name):
    """Download a single clip using ffmpeg"""
    print(f"Downloading clip: {output_name} (start: {start_time}, duration: {duration})")
    
    if audio_url:
        # Separate video and audio streams
        cmd = [
            'ffmpeg',
            '-ss', start_time,
            '-i', video_url,
            '-ss', start_time,
            '-i', audio_url,
            '-t', duration,
            '-map', '0:v',
            '-map', '1:a',
            '-c', 'copy',
            '-y',
            output_name
        ]
    else:
        # Single merged stream
        cmd = [
            'ffmpeg',
            '-ss', start_time,
            '-i', video_url,
            '-t', duration,
            '-c', 'copy',
            '-y',
            output_name
        ]
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )
        print(f"✓ Successfully created: {output_name}\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to create: {output_name}")
        print(f"Error: {e.stderr}\n")
        return False


def main():
    if len(sys.argv) < 2:
        print("Usage: python download_clips.py <input.json>")
        print("\nInput JSON format:")
        print('{')
        print('  "url": "https://www.youtube.com/watch?v=VIDEO_ID",')
        print('  "output_folder": "folder_name",')
        print('  "clips": [')
        print('    {')
        print('      "start": "00:10:30",')
        print('      "duration": "00:00:45",')
        print('      "output": "clip1.mp4"')
        print('    }')
        print('  ]')
        print('}')
        sys.exit(1)
    
    input_file = Path(sys.argv[1])
    
    if not input_file.exists():
        print(f"Error: Input file '{input_file}' not found")
        sys.exit(1)
    
    # Load the JSON input
    try:
        with open(input_file, 'r') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
        sys.exit(1)
    
    youtube_url = data.get('url')
    clips = data.get('clips', [])
    
    if not youtube_url:
        print("Error: No 'url' field found in JSON")
        sys.exit(1)
    
    if not clips:
        print("Error: No 'clips' array found in JSON")
        sys.exit(1)
    
    # Get video and audio URLs
    print(f"Fetching video and audio URLs from: {youtube_url}")
    video_url, audio_url = get_video_urls(youtube_url)
    
    print(f"Video URL: {video_url[:100]}...")
    if audio_url:
        print(f"Audio URL: {audio_url[:100]}...")
    print()

    # Create output folder if specified
    output_folder = data.get('output_folder')
    if output_folder:
        output_path = Path(output_folder)
        output_path.mkdir(parents=True, exist_ok=True)
    
    # Download each clip
    success_count = 0
    for i, clip in enumerate(clips, 1):
        start = clip.get('start')
        duration = clip.get('duration')
        end = clip.get('end')
        if end and not duration:
            # Calculate duration from start and end
            h1, m1, s1 = map(int, start.split(':'))
            h2, m2, s2 = map(int, end.split(':'))
            total_start = h1 * 3600 + m1 * 60 + s1
            total_end = h2 * 3600 + m2 * 60 + s2
            duration_seconds = total_end - total_start
            duration = f"{duration_seconds // 3600:02}:{(duration_seconds % 3600) // 60:02}:{duration_seconds % 60:02}"

        output = output_path / clip.get('output') if output_folder else clip.get('output')
        
        if not all([start, duration, output]):
            print(f"Warning: Skipping clip {i} - missing required fields (start, duration/end, output)")
            continue
        
        if download_clip(video_url, audio_url, start, duration, output):
            success_count += 1
    
    print(f"Done! Successfully downloaded {success_count}/{len(clips)} clips")


if __name__ == '__main__':
    main()
