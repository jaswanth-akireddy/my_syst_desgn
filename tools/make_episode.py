"""Render an episode script into an MP3 with two voices and chapter markers.

Script format (one line per turn):
    # Title line (ignored)
    ## Chapter title  -> starts a chapter (and adds a short pause)
    ASHA: text spoken by Asha
    DEV: text spoken by Dev
    [pause]          -> a longer silence

Rendering is resumable: each line is cached as a .npy file in --cache, so an
interrupted run continues where it stopped.

Usage:
    pip install kokoro-onnx soundfile   # plus ffmpeg on PATH
    # model files: https://github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0)
    python tools/make_episode.py episodes/01-x/script.md audio/ep01-x.mp3 --models DIR --title "..."
Writes the MP3 and a chapters.json next to the script.
"""
import argparse, subprocess, tempfile, os, re, json, hashlib
import numpy as np
import soundfile as sf

VOICES = {"ASHA": "af_heart", "DEV": "am_michael"}
SR = 24000
GAP, PAUSE, CHAPTER_GAP = 0.35, 1.2, 1.6


def parse(path):
    items = []
    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        if not line or (line.startswith("#") and not line.startswith("## ")):
            continue
        if line.startswith("## "):
            items.append(("chapter", line[3:].strip()))
        elif line == "[pause]":
            items.append(("pause", None))
        else:
            m = re.match(r"^(ASHA|DEV):\s*(.+)$", line)
            if not m:
                raise SystemExit(f"Unrecognised line: {line[:70]}")
            items.append(("say", m.groups()))
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("out_mp3")
    ap.add_argument("--models", default=".")
    ap.add_argument("--cache", default="/tmp/sdd-cache")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--title", default=None)
    ap.add_argument("--render-only", action="store_true", help="fill the cache, don't assemble")
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)

    items = parse(a.script)
    kok = None

    def line_audio(who, text):
        nonlocal kok
        key = hashlib.sha1(f"{who}|{a.speed}|{text}".encode()).hexdigest()
        p = os.path.join(a.cache, key + ".npy")
        if os.path.exists(p):
            return np.load(p)
        if kok is None:
            from kokoro_onnx import Kokoro
            kok = Kokoro(os.path.join(a.models, "kokoro-v1.0.onnx"), os.path.join(a.models, "voices-v1.0.bin"))
        audio, sr = kok.create(text, voice=VOICES[who], speed=a.speed, lang="en-us")
        audio = audio.astype(np.float32)
        np.save(p + ".tmp.npy", audio)
        os.replace(p + ".tmp.npy", p)
        return audio

    if a.render_only:
        todo = [x for x in items if x[0] == "say"]
        for i, (_, (who, text)) in enumerate(todo):
            line_audio(who, text)
        print(f"cached {len(todo)} lines")
        return

    parts, chapters, t = [], [], 0.0
    def add(arr):
        nonlocal t
        parts.append(arr); t += len(arr) / SR
    for kind, val in items:
        if kind == "chapter":
            if parts:
                add(np.zeros(int(SR * CHAPTER_GAP), np.float32))
            chapters.append({"title": val, "start": round(t, 1)})
        elif kind == "pause":
            add(np.zeros(int(SR * PAUSE), np.float32))
        else:
            add(line_audio(*val))
            add(np.zeros(int(SR * GAP), np.float32))

    wav = np.concatenate(parts)
    with tempfile.TemporaryDirectory() as td:
        w = os.path.join(td, "ep.wav")
        sf.write(w, wav, SR)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", w,
               "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "24000",
               "-ac", "1", "-b:a", "48k"]
        if a.title:
            cmd += ["-metadata", f"title={a.title}", "-metadata", "artist=System Design Daily",
                    "-metadata", "album=System Design Daily"]
        subprocess.run(cmd + [a.out_mp3], check=True)
    meta = {"duration": round(t, 1), "chapters": chapters}
    json.dump(meta, open(os.path.join(os.path.dirname(a.script), "chapters.json"), "w"), indent=1)
    print(f"{a.out_mp3}: {t/60:.1f} min, {len(chapters)} chapters")


if __name__ == "__main__":
    main()
