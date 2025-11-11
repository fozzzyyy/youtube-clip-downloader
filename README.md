# Youtube clip downloader

## Installation
1. Install [python](https://www.python.org/)
    - Check it is installed correctly by running `python` on the command line

1. Install [yt-dlp](https://github.com/yt-dlp/yt-dlp)
    - Check it is installed correctly by running `yt-dlp` on the command line
    - Update if needed, follow instructions at the above page

1. Install [ffmpeg](https://www.ffmpeg.org/)
    - Check it is installed correctly by running `ffmpeg` on the command line

1. Download this repo, either
    - Run `git clone https://github.com/fozzzyyy/youtube-clip-downloader` on the command line, OR
    - Click `Code` above, then `Download ZIP`, and extract zip to a folder

1. Copy [example.json](example.json) and modify the fields

1. Open the folder in the command line and run `python download_clips.py <your_filename>.json`

## Input file format
```json
{
  "url": "https://www.youtube.com/watch?v=...", // replace with chosen video
  "output_folder": "example_clips", // clips will be saved in this folder
  "clips": [ // each section inside clips enclosed with {} defines its own clip and can have as many or as few clips as desired
    {
      "start": "01:33:02", // timestamp of start of clip
      "duration": "00:01:19", // length of clip
      "output": "video1.mp4"
    },
    {
      "start": "01:47:49",
      "end": "01:49:27", // optional instead of duration, timestamp of end of clip
      "output": "video2.mp4"
    },
  ]
}
```