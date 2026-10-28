"""Encode the raw demo recording to an H.264 MP4 for the meeting.

Model-wait segments (from readiness_demo_timeline.json) are sped up and labeled on screen
as sped up; everything else plays at real speed.
"""
import json
import subprocess
from pathlib import Path

import imageio_ffmpeg

OUT = Path(__file__).resolve().parent / "output"
RAW = OUT / "readiness_demo_raw.webm"
MP4 = OUT / "Readiness_Demo.mp4"
SPEED = 4
FONT = "C\\:/Windows/Fonts/arialbd.ttf"


def main():
    waits = json.loads((OUT / "readiness_demo_timeline.json").read_text())["model_waits_s"]
    segments, t = [], 0.0
    for start, end in waits:
        segments.append((t, start, False))
        segments.append((start, end, True))
        t = end
    segments.append((t, None, False))

    parts, labels = [], []
    for i, (a, b, fast) in enumerate(segments):
        trim = f"trim=start={a}" + (f":end={b}" if b is not None else "")
        chain = f"[0:v]{trim},setpts=PTS-STARTPTS"
        if fast:
            secs = round(b - a)
            chain += (f",setpts=PTS/{SPEED},drawtext=fontfile='{FONT}':"
                      f"text='Model running · sped up {SPEED}x (actual wait ≈ {secs} s)':"
                      "x=w-tw-40:y=70:fontsize=26:fontcolor=white:box=1:boxcolor=0xB8860B@0.9:boxborderw=12")
        parts.append(chain + f"[v{i}]")
        labels.append(f"[v{i}]")
    graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(labels)}:v=1:a=0[out]"

    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(RAW),
                    "-filter_complex", graph, "-map", "[out]", "-r", "30", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium", "-movflags", "+faststart",
                    str(MP4)], check=True)
    print("wrote", MP4)


if __name__ == "__main__":
    main()
