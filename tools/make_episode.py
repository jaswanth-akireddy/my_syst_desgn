"""Render an episode script into an MP3 with two voices.

Script format (one line per turn):
    # Title line (ignored)
    ASHA: text spoken by Asha
    DEV: text spoken by Dev
    [pause]          -> a longer silence, e.g. between sections

Usage:
    pip install kokoro-onnx soundfile
    # model files from https://github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0)
    python tools/make_episode.py episodes/00-orientation/script.md audio/ep00.mp3 --models /path/to/models
"""
import argparse, subprocess, tempfile, os, re
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

VOICES = {"ASHA": "af_heart", "DEV": "am_michael"}
SR = 24000


def silence(sec):
    return np.zeros(int(SR * sec), dtype=np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("out_mp3")
    ap.add_argument("--models", default=".")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--title", default=None)
    a = ap.parse_args()

    k = Kokoro(os.path.join(a.models, "kokoro-v1.0.onnx"), os.path.join(a.models, "voices-v1.0.bin"))
    parts = []
    for raw in open(a.script, encoding="utf-8"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line == "[pause]":
            parts.append(silence(1.2))
            continue
        m = re.match(r"^(ASHA|DEV):\s*(.+)$", line)
        if not m:
            raise SystemExit(f"Unrecognised line: {line[:60]}")
        who, text = m.groups()
        audio, sr = k.create(text, voice=VOICES[who], speed=a.speed, lang="en-us")
        assert sr == SR
        parts.append(audio.astype(np.float32))
        parts.append(silence(0.35))

    wav = np.concatenate(parts)
    with tempfile.TemporaryDirectory() as td:
        w = os.path.join(td, "ep.wav")
        sf.write(w, wav, SR)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", w,
               "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
               "-ac", "1", "-b:a", "64k"]
        if a.title:
            cmd += ["-metadata", f"title={a.title}", "-metadata", "artist=System Design Daily",
                    "-metadata", "album=System Design Daily"]
        subprocess.run(cmd + [a.out_mp3], check=True)
    print(f"{a.out_mp3}: {len(wav)/SR/60:.1f} min")


if __name__ == "__main__":
    main()
