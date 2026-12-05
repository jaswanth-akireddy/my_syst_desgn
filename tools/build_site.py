"""Build episodes.json and feed.xml from catalog.json and the files in episodes/ and audio/.

An episode counts as released when audio/<slug>.mp3 and episodes/<slug>/chapters.json exist.
Run from the repo root:  python tools/build_site.py
"""
import json, os, html, datetime
from email.utils import format_datetime

try:
    import markdown
    md = lambda s: markdown.markdown(s, extensions=["tables"])
except ImportError:  # fallback: preformatted text
    md = lambda s: "<pre>" + html.escape(s) + "</pre>"

cat = json.load(open("catalog.json"))
show = cat["show"]
base = show["base_url"]
out = {"show": show, "phases": []}
released = []

for ph in cat["phases"]:
    eps = []
    for e in ph["episodes"]:
        e = dict(e)
        mp3 = f"audio/{e['slug']}.mp3"
        chap = f"episodes/{e['slug']}/chapters.json"
        notes = f"episodes/{e['slug']}/notes.md"
        if os.path.exists(mp3) and os.path.exists(chap):
            meta = json.load(open(chap))
            e.update(released=True, audio=mp3, duration=meta["duration"], chapters=meta["chapters"],
                     bytes=os.path.getsize(mp3), script=f"episodes/{e['slug']}/script.md")
            if os.path.exists(notes):
                e["notes_html"] = md(open(notes, encoding="utf-8").read())
            released.append(e)
        else:
            e["released"] = False
        eps.append(e)
    out["phases"].append({"name": ph["name"], "episodes": eps})

json.dump(out, open("episodes.json", "w"), indent=1)

# Podcast RSS feed (newest first). Dates are spaced a day apart so apps keep the order.
start = datetime.datetime(2026, 12, 5, 6, 0, tzinfo=datetime.timezone.utc)
items = []
for e in sorted(released, key=lambda x: -x["num"]):
    d = int(e["duration"])
    items.append(f"""  <item>
   <title>{html.escape(f"{e['num']:02d}. {e['title']}")}</title>
   <guid isPermaLink="false">sdd-{e['slug']}</guid>
   <pubDate>{format_datetime(start + datetime.timedelta(days=e['num']))}</pubDate>
   <enclosure url="{base}{e['audio']}" length="{e['bytes']}" type="audio/mpeg"/>
   <itunes:duration>{d//3600:02d}:{d%3600//60:02d}:{d%60:02d}</itunes:duration>
   <itunes:episode>{e['num']}</itunes:episode>
   <description>{html.escape(e['title'])}</description>
  </item>""")
feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">
 <channel>
  <title>{html.escape(show['title'])}</title>
  <link>{base}</link>
  <language>en</language>
  <description>{html.escape(show['description'])}</description>
  <itunes:author>System Design Daily</itunes:author>
  <itunes:explicit>false</itunes:explicit>
  <itunes:category text="Technology"/>
  <itunes:type>serial</itunes:type>
{chr(10).join(items)}
 </channel>
</rss>
"""
open("feed.xml", "w").write(feed)
print(f"{len(released)} released episodes")
