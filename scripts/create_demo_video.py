#!/usr/bin/env python3
"""Create a silent, captioned demo video from the latest evidence renders."""

from __future__ import annotations

from pathlib import Path

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "assets" / "evidence"
OUTPUT = ROOT / "demo" / "lumon-harbor-task-factory.mp4"
WIDTH, HEIGHT, FPS = 1920, 1080, 24
BG = (12, 18, 30)
TEXT = (241, 245, 250)
MUTED = (164, 177, 195)
BLUE = (34, 117, 242)
ORANGE = (255, 127, 38)
GREEN = (80, 202, 139)
RED = (255, 104, 93)


def font_paths() -> tuple[str, str]:
    mono = Path("/System/Library/Fonts/Menlo.ttc")
    arial = Path("/System/Library/Fonts/Supplemental/Arial.ttf")
    dejavu_mono = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")
    dejavu = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    return (str(mono if mono.exists() else dejavu_mono), str(arial if arial.exists() else dejavu))


def fonts():
    mono_path, sans_path = font_paths()
    return {
        "title": ImageFont.truetype(sans_path, 54),
        "subtitle": ImageFont.truetype(sans_path, 28),
        "label": ImageFont.truetype(sans_path, 22),
        "caption": ImageFont.truetype(sans_path, 25),
        "mono": ImageFont.truetype(mono_path, 24),
    }


FONTS = fonts()


def gradient() -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    for y in range(HEIGHT):
        t = y / HEIGHT
        color = tuple(int(BG[i] * (1 - t) + (20, 32, 52)[i] * t) for i in range(3))
        draw.line((0, y, WIDTH, y), fill=color)
    return image


def intro_slide() -> Image.Image:
    image = gradient()
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((98, 112, 1845, 960), radius=34, fill=(19, 28, 44), outline=(49, 68, 91), width=2)
    draw.rounded_rectangle((1450, 112, 1845, 960), radius=34, fill=(24, 45, 68))
    draw.rectangle((1450, 112, 1500, 960), fill=(24, 45, 68))

    draw.text((170, 175), "LUMON  /  HARBOR 0.25.x", font=FONTS["label"], fill=ORANGE)
    draw.text((170, 285), "Automated Coding", font=FONTS["title"], fill=TEXT)
    draw.text((170, 355), "Task Factory", font=FONTS["title"], fill=TEXT)
    draw.text((170, 465), "A reproducible validation prototype", font=FONTS["subtitle"], fill=MUTED)
    draw.text((170, 520), "One pinned Click task · Docker · blind verifier", font=FONTS["label"], fill=MUTED)

    cards = [
        ("LINT", "clean", GREEN),
        ("NOP", "0.0", BLUE),
        ("ORACLE", "1.0", GREEN),
        ("MUTANT", "0.0", ORANGE),
    ]
    for index, (name, value, accent) in enumerate(cards):
        y = 260 + index * 132
        draw.rounded_rectangle((1535, y, 1770, y + 94), radius=18, fill=(31, 47, 67), outline=(64, 85, 110), width=1)
        draw.text((1560, y + 17), name, font=FONTS["label"], fill=MUTED)
        draw.text((1560, y + 48), value, font=FONTS["subtitle"], fill=accent)

    draw.text((170, 850), "DEMO  ·  30 SEC  ·  SILENT CAPTIONS", font=FONTS["label"], fill=(112, 143, 180))
    return image


def evidence_slide(number: str, heading: str, caption: str, filename: str, accent) -> Image.Image:
    image = gradient()
    draw = ImageDraw.Draw(image)
    draw.text((105, 28), number, font=FONTS["label"], fill=accent)
    draw.text((190, 23), heading, font=FONTS["subtitle"], fill=TEXT)

    screenshot = Image.open(EVIDENCE / filename).convert("RGB")
    screenshot = ImageOps.contain(screenshot, (1680, 945), method=Image.Resampling.LANCZOS)
    x = (WIDTH - screenshot.width) // 2
    y = 84 + (945 - screenshot.height) // 2
    draw.rounded_rectangle((x - 3, y - 3, x + screenshot.width + 3, y + screenshot.height + 3), radius=14, fill=(51, 66, 85))
    image.paste(screenshot, (x, y))

    draw.rounded_rectangle((100, 1001, 1820, 1060), radius=14, fill=(21, 32, 48))
    draw.text((130, 1018), caption, font=FONTS["caption"], fill=TEXT)
    return image


def outro_slide() -> Image.Image:
    image = gradient()
    draw = ImageDraw.Draw(image)
    draw.text((120, 118), "Validation complete", font=FONTS["title"], fill=TEXT)
    draw.text((124, 202), "The four gates measure both task validity and test strength.", font=FONTS["subtitle"], fill=MUTED)

    rows = [
        ("HARBOR LINT", "CLEAN", GREEN),
        ("NOP BASELINE", "0.0", BLUE),
        ("ORACLE PATCH", "1.0", GREEN),
        ("MUTATION", "0.0", RED),
    ]
    for i, (label, result, accent) in enumerate(rows):
        x = 125 + i * 420
        draw.rounded_rectangle((x, 355, x + 370, 590), radius=22, fill=(23, 36, 54), outline=(57, 75, 96), width=2)
        draw.text((x + 28, 402), label, font=FONTS["label"], fill=MUTED)
        draw.text((x + 28, 466), result, font=FONTS["title"], fill=accent)

    draw.rounded_rectangle((125, 690, 1785, 880), radius=22, fill=(24, 42, 62))
    draw.text((165, 730), "CURRENT VERTICAL", font=FONTS["label"], fill=ORANGE)
    draw.text((165, 780), "One pinned Click task · multi-repository five-task generation remains next.", font=FONTS["subtitle"], fill=TEXT)
    draw.text((125, 954), "Lumon  ·  Harbor task factory prototype", font=FONTS["label"], fill=MUTED)
    return image


def slide_frames(slide: Image.Image, seconds: float):
    frame = np.asarray(slide, dtype=np.uint8)
    for _ in range(round(seconds * FPS)):
        yield frame


def transition_frames(start: Image.Image, end: Image.Image, seconds: float = 0.35):
    count = round(seconds * FPS)
    for i in range(count):
        alpha = (i + 1) / count
        yield np.asarray(Image.blend(start, end, alpha), dtype=np.uint8)


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    slides = [
        (intro_slide(), 4.0),
        (evidence_slide("01 / 04", "Static task lint", "No lint findings · exit code 0", "01-harbor-lint.png", GREEN), 4.5),
        (evidence_slide("02 / 04", "Nop baseline", "The untouched source fails the Unicode check · reward 0.0", "02-nop-baseline.png", BLUE), 4.5),
        (evidence_slide("03 / 04", "Oracle reference", "The casefold patch passes all verifier checks · reward 1.0", "03-oracle-pass.png", GREEN), 4.5),
        (evidence_slide("04 / 04", "Mutation check", "The broken patch is rejected by the Unicode regression · reward 0.0", "04-mutation-rejected.png", RED), 4.5),
        (outro_slide(), 4.0),
    ]

    with imageio.get_writer(
        OUTPUT,
        fps=FPS,
        codec="libx264",
        quality=8,
        macro_block_size=1,
        ffmpeg_params=["-pix_fmt", "yuv420p", "-movflags", "+faststart"],
    ) as writer:
        for index, (slide, seconds) in enumerate(slides):
            for frame in slide_frames(slide, seconds):
                writer.append_data(frame)
            if index < len(slides) - 1:
                for frame in transition_frames(slide, slides[index + 1][0]):
                    writer.append_data(frame)

    print(f"Wrote {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
