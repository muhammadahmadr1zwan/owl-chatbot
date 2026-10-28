"""Encode demos/assignment_readiness_raw.webm to demos/assignment_readiness_demo.mp4 (H.264, 1920x1080).

Model-wait segments from the timeline are sped up and labeled "Processing wait shortened" on screen;
everything else plays at real speed.
"""
import json
import subprocess
from pathlib import Path

import imageio_ffmpeg

OUT = Path(__file__).resolve().parents[1] / "demos"
RAW = OUT / "assignment_readiness_raw.webm"
MP4 = OUT / "assignment_readiness_demo.mp4"
SPEED = 6
FONT = "C\\:/Windows/Fonts/arialbd.ttf"


def main():
    waits = json.loads((OUT / "assignment_readiness_timeline.json").read_text())["model_waits_s"]
    segments, t = [], 0.0
    for start, end in waits:
        segments += [(t, start, False), (start, end, True)]
        t = end
    segments.append((t, None, False))

    parts, labels = [], []
    for i, (a, b, fast) in enumerate(segments):
        chain = f"[0:v]trim=start={a}" + (f":end={b}" if b is not None else "") + ",setpts=PTS-STARTPTS"
        if fast:
            chain += (f",setpts=PTS/{SPEED},drawtext=fontfile='{FONT}':"
                      f"text='Processing wait shortened (actual wait {round(b - a)} s)':"
                      "x=w-tw-40:y=40:fontsize=34:fontcolor=white:box=1:boxcolor=0x8E6F3E@0.95:boxborderw=14")
        parts.append(chain + f"[v{i}]")
        labels.append(f"[v{i}]")
    graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(labels)}:v=1:a=0[out]"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(RAW),
                    "-filter_complex", graph, "-map", "[out]", "-r", "30", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", "-movflags", "+faststart",
                    str(MP4)], check=True)
    print("wrote", MP4)


if __name__ == "__main__":
    main()
