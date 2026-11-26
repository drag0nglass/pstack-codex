---
name: ketchup-video
description: "Render a short subtitled video of recent work and list decisions waiting on the user."
---

# Ketchup video

Use [Ketchup](../ketchup/SKILL.md) for current facts, starting at the most recent real user message before this request. Lead with the outcome. Use a few actual screenshots, recorded frames, diffs or diagrams, each showing one point. Preserve scale, labels and color meanings across slides. Indicate open calls in the reply, with the same option names used in the video.

Choose one short subtitle per slide. Include only visible or independently confirmed information. Use up to ten slides and count new words in each screenshot or annotation. Make the hold long enough to read them. Add a slide only when it changes what the viewer knows.

With a local FFmpeg build that includes libass and libx264, run the [video renderer](scripts/render.py) from a scratch directory. The input is a JSON array of entries with `image`, `caption`, optional `new_words` and optional `hold_seconds`. The script produces a silent landscape MP4 with transitions and burned subtitles in a separate strip.

```sh
python3 <skill-dir>/scripts/render.py slides.json recap.mp4
```

Inspect a frame from each hold at chat size. Check captions fit, original visuals are unobscured and the result plays. Embed or link the actual artifact. If rendering or preview fails, say what failed and provide the decisions and text recap.
