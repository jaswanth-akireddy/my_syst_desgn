# System Design Daily 🎧

A long-form audio course to take you from zero to genuinely strong at system design, made for listening on earbuds while you work.
Two hosts: **Asha** explains, **Dev** asks the questions a learner would ask. Episodes run about 40–55 minutes, with chapters.

**▶ Listen on the website:** https://jaswanth-akireddy.github.io/my_syst_desgn/
Playback speed from 0.75× to 2.5×, skip ±15/30 s, chapters, show notes, and your position is remembered.
Works with lock-screen and earbud controls on your phone.

**Podcast app:** add `https://jaswanth-akireddy.github.io/my_syst_desgn/feed.xml` in any app that lets you follow a show by RSS URL.

## What's here
- [ROADMAP.md](ROADMAP.md) — the full 27-episode path from foundations to mock interviews (★ = most common at mid level)
- `episodes/<slug>/script.md` — the full script, `notes.md` — a one-page summary
- `audio/` — the MP3s
- `index.html`, `episodes.json`, `feed.xml` — the website and podcast feed

## Making episodes
Audio is generated locally with the open-source [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) text-to-speech model.

```bash
pip install kokoro-onnx soundfile markdown   # plus ffmpeg
python tools/make_episode.py episodes/06-consistency/script.md audio/06-consistency.mp3 --models /path/to/kokoro-models --title "06. Consistency"
python tools/build_site.py   # refresh episodes.json and feed.xml
```

Script format: `## Chapter title`, then one line per turn (`ASHA: …` / `DEV: …`), with `[pause]` between sections.
