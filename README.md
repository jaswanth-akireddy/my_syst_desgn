# System Design Daily 🎧

A daily audio course to get really good at system design, made for listening on earbuds while you work.
Two hosts: **Asha** explains, **Dev** asks the questions a learner would ask.

- **Listen:** MP3s are in [`audio/`](audio/). On GitHub, open a file and press *View raw* or download it.
- **Read:** each episode has a script and short notes in [`episodes/`](episodes/).
- **The path:** [ROADMAP.md](ROADMAP.md) — about 72 episodes in 8 phases, from foundations to the interview playbook, patterns, technologies, case studies, senior/staff depth and mock interviews.

## Episodes so far
| # | Episode | Length |
|---|---|---|
| 00 | [The map: what system design is and how you're graded](episodes/00-orientation/) | 7.8 min |
| 01 | [How a request travels: DNS, TCP, HTTP, load balancers, real-time](episodes/01-how-a-request-travels/) | 9.2 min |
| 02 | [Numbers that matter: latency, throughput, back-of-envelope math](episodes/02-numbers-that-matter/) | 7.7 min |

## Making an episode
Audio is generated locally with the open-source [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) text-to-speech model:

```bash
pip install kokoro-onnx soundfile   # plus ffmpeg
python tools/make_episode.py episodes/03-scaling/script.md audio/ep03-scaling.mp3 --models /path/to/kokoro-models
```

Scripts use one line per turn: `ASHA: ...`, `DEV: ...`, and `[pause]` between sections.
