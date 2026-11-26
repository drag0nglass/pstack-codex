#!/usr/bin/env python3
"""Render a short silent landscape recap from real stills and subtitles."""

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile

WIDTH, SLIDE_HEIGHT, CAPTION_HEIGHT = 1280, 616, 104
FPS = 24
FADE = 0.25


def subtitle_time(seconds):
    tick = round(seconds * 100)
    minutes, tick = divmod(tick, 6000)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{tick // 100:02d}.{tick % 100:02d}"


def slides_from(path):
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list) or not 1 <= len(raw) <= 10:
        raise ValueError("supply between one and ten slides")
    slides = []
    for index, slide in enumerate(raw, 1):
        if not isinstance(slide, dict) or set(slide) - {"image", "caption", "hold_seconds", "new_words"}:
            raise ValueError(f"invalid slide {index}")
        if not all(isinstance(slide.get(key), str) and slide[key].strip() for key in ("image", "caption")):
            raise ValueError(f"slide {index} requires an image and caption")
        image = (path.parent / slide["image"]).resolve(strict=True)
        if image.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp", ".ppm"} or not image.is_file():
            raise ValueError(f"slide {index} must be a still image")
        caption = " ".join(slide["caption"].split())
        if len(caption) > 165:
            raise ValueError(f"slide {index} caption is too long for the video")
        words = slide.get("new_words", 0)
        if type(words) is not int or words < 0:
            raise ValueError(f"slide {index} new_words must be a nonnegative integer")
        minimum = max(2, math.ceil((len(caption.split()) + words) / 3))
        hold = slide.get("hold_seconds", minimum)
        if type(hold) not in {int, float} or not minimum <= hold <= 30:
            raise ValueError(f"slide {index} needs a hold between {minimum} and 30 seconds")
        slides.append((image, caption, hold))
    return slides


def ass(slides):
    return """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 0

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Main,Arial,33,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,70,70,28,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
""" + "\n".join(slides) + "\n"


def render(ffmpeg, slides, output):
    if output.suffix.lower() != ".mp4":
        raise ValueError("output must end in .mp4")
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"output already exists: {output}")
    with tempfile.TemporaryDirectory(prefix="pstack-recap-", dir=output.parent) as temporary:
        folder = Path(temporary)
        cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-filter_complex_threads", "1"]
        filters, captions = [], []
        start = 0
        for index, (image, caption, hold) in enumerate(slides):
            intro = FADE if index else 0
            outro = FADE if index + 1 < len(slides) else 0
            time = intro + hold + outro
            cmd.extend(["-loop", "1", "-framerate", str(FPS), "-t", str(time), "-i", str(image)])
            video = (
                f"[{index}:v]scale={WIDTH}:{SLIDE_HEIGHT}:force_original_aspect_ratio=decrease:"
                f"force_divisible_by=2,pad={WIDTH}:{SLIDE_HEIGHT}:(ow-iw)/2:(oh-ih)/2:color=0x10161d,"
                f"setsar=1,fps={FPS},format=yuv420p"
            )
            if intro:
                video += f",fade=t=in:st=0:d={intro}"
            if outro:
                video += f",fade=t=out:st={intro + hold}:d={outro}"
            filters.append(video + f",pad={WIDTH}:{SLIDE_HEIGHT + CAPTION_HEIGHT}:0:0:color=0x10161d[v{index}]")
            # ASS override sequences must not originate in captions.
            caption = caption.translate(str.maketrans({"\\": "／", "{": "（", "}": "）"}))
            captions.append(f"Dialogue: 0,{subtitle_time(start + intro)},{subtitle_time(start + intro + hold)},"
                            f"Main,,0,0,0,,{caption}")
            start += time
        (folder / "captions.ass").write_text(ass(captions), encoding="utf-8")
        combined = "".join(f"[v{i}]" for i in range(len(slides)))
        filters.append(combined + f"concat=n={len(slides)}:v=1:a=0,ass=captions.ass[out]")
        cmd.extend(["-filter_complex", ";".join(filters), "-map", "[out]", "-an", "-c:v", "libx264",
                    "-preset", "fast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "preview.mp4"])
        subprocess.run(cmd, cwd=folder, check=True)
        # A hard link publishes atomically and refuses to overwrite a racing output.
        output.hardlink_to(folder / "preview.mp4")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slides", type=Path, help="JSON array of image/caption entries")
    parser.add_argument("output", type=Path)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    try:
        command = shutil.which(args.ffmpeg)
        if not command:
            raise ValueError("FFmpeg with libass and libx264 is required")
        render(str(Path(command).resolve()), slides_from(args.slides.resolve()), args.output.absolute())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"ketchup video: {error}\n")


if __name__ == "__main__":
    main()
