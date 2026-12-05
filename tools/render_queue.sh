#!/bin/bash
# Render every episode that has a script but no MP3. Safe to run several copies: each claims an episode with a lock dir.
# Usage: tools/render_queue.sh MODELS_DIR
cd "$(dirname "$0")/.."
for d in episodes/*/; do
  slug=$(basename "$d")
  [ -f "$d/script.md" ] || continue
  [ -f "audio/$slug.mp3" ] && continue
  mkdir "/tmp/lock-$slug" 2>/dev/null || continue
  title=$(head -1 "$d/script.md" | sed -E 's/^# Episode ([0-9]+) — /\1. /')
  python3 tools/make_episode.py "$d/script.md" "audio/$slug.mp3" --models "$1" --title "$title" >> "/tmp/render-$slug.log" 2>&1 \
    && echo "done $slug" >> /tmp/render-done.log || { echo "FAILED $slug" >> /tmp/render-done.log; rmdir "/tmp/lock-$slug"; }
done
