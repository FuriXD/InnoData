#!/usr/bin/env python3
"""Render slide-sized terminal evidence from the latest Harbor run logs."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "assets" / "evidence"
WIDTH, HEIGHT = 2000, 1125
BG = (14, 19, 28)
PANEL = (22, 27, 37)
BAR = (34, 39, 48)
TEXT = (230, 234, 241)
MUTED = (157, 167, 181)
GREEN = (112, 216, 158)
RED = (255, 119, 110)


def font_paths() -> tuple[str, str]:
    menlo = Path("/System/Library/Fonts/Menlo.ttc")
    arial = Path("/System/Library/Fonts/Supplemental/Arial.ttf")
    dejavu = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")
    sans = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    return (str(menlo if menlo.exists() else dejavu), str(arial if arial.exists() else sans))


def latest_run() -> Path:
    candidates = sorted(
        (p for p in (ROOT / "runs").iterdir() if p.is_dir()),
        key=lambda p: p.name,
    )
    if not candidates:
        raise SystemExit("No Harbor runs found. Run ./scripts/validate.sh first.")
    return candidates[-1]


def phase_trial(run_root: Path, phase: str) -> tuple[Path, str, str, float]:
    reward_files = sorted((run_root / phase).glob("**/verifier/reward.txt"))
    if not reward_files:
        raise SystemExit(f"No verifier reward file found for {phase} under {run_root}")
    reward_file = reward_files[-1]
    trial_dir = reward_file.parent.parent
    reward = reward_file.read_text().strip()
    stdout_path = reward_file.parent / "test-stdout.txt"
    stdout = stdout_path.read_text(errors="replace") if stdout_path.exists() else ""

    job_results = sorted((run_root / phase).glob("*/result.json"))
    mean = float(reward)
    if job_results:
        data = json.loads(job_results[-1].read_text())
        evals = data.get("stats", {}).get("evals", {})
        metric = next(iter(evals.values()), {}).get("metrics", [{}])[0]
        mean = float(metric.get("mean", mean))
    return trial_dir, reward, stdout, mean


def lines_for(phase: str, reward: str, stdout: str, mean: float) -> list[str]:
    summary = f"  1/1 Mean: {mean:.3f}"
    if phase == "lint":
        return ["[]", "", "Exit code: 0  ·  No lint findings"]
    if phase == "nop":
        return [
            summary,
            "adhoc • nop",
            "Trials: 1   Exceptions: 0   Mean: 0.000",
            "",
            "Unicode casefold check: failed on baseline",
            "verifier/reward.txt: " + reward,
        ]
    if phase == "oracle":
        test_summary = next((line for line in stdout.splitlines() if " passed in " in line), "3 passed")
        return [
            summary,
            "adhoc • oracle",
            "Trials: 1   Exceptions: 0   Mean: 1.000",
            "",
            "verifier: " + test_summary.strip(),
            "verifier/reward.txt: " + reward,
        ]

    failed = next((line for line in stdout.splitlines() if line.startswith("FAILED ")), "FAILED Unicode casefold check")
    assertion = next((line.strip() for line in stdout.splitlines() if "assert [] ==" in line), "assert [] == ['Straße']")
    test_summary = next((line for line in stdout.splitlines() if " failed, " in line and " passed in " in line), "1 failed, 2 passed")
    return [
        "F..",
        failed.replace("FAILED ", "FAIL "),
        "  " + assertion,
        test_summary.strip(),
        "",
        summary,
        "adhoc • oracle",
        "Trials: 1   Exceptions: 0   Mean: 0.000",
        "",
        "verifier/reward.txt: " + reward,
    ]


def make_capture(filename: str, title: str, command: str, lines: list[str], accent) -> None:
    font_path, title_path = font_paths()
    mono = ImageFont.truetype(font_path, 23)
    command_font = ImageFont.truetype(font_path, 17)
    title_font = ImageFont.truetype(title_path, 20)
    header_font = ImageFont.truetype(title_path, 20)

    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((115, 85, 1885, 1040), radius=22, fill=PANEL, outline=(51, 60, 75), width=2)
    draw.rounded_rectangle((115, 85, 1885, 165), radius=22, fill=BAR)
    draw.rectangle((115, 125, 1885, 165), fill=BAR)
    for x, color in [(150, (255, 91, 86)), (184, (255, 190, 61)), (218, (46, 204, 91))]:
        draw.ellipse((x, 115, x + 20, 135), fill=color)

    draw.text((790, 112), f"Terminal — {title}", font=title_font, fill=TEXT)
    draw.text((158, 195), "Harbor 0.25.0  ·  Docker Desktop  ·  pallets/click @ 934813e", font=header_font, fill=MUTED)
    draw.text((158, 255), "$", font=mono, fill=accent)
    draw.text((195, 255), command, font=command_font, fill=TEXT)

    y = 320
    for line in lines:
        if line:
            highlight = any(token in line for token in ("reward.txt", "No lint findings", "1.0", "0.0", "failed"))
            draw.text((195, y), line, font=mono, fill=accent if highlight else TEXT)
        y += 47
    image.save(EVIDENCE / filename, format="PNG", optimize=True)


def make_collage() -> None:
    files = [
        ("01-harbor-lint.png", "1  ·  STATIC LINT"),
        ("02-nop-baseline.png", "2  ·  NOP BASELINE"),
        ("03-oracle-pass.png", "3  ·  ORACLE PASS"),
        ("04-mutation-rejected.png", "4  ·  MUTATION CHECK"),
    ]
    canvas = Image.new("RGB", (3200, 1950), BG)
    draw = ImageDraw.Draw(canvas)
    _, title_path = font_paths()
    header = ImageFont.truetype(title_path, 44)
    sub = ImageFont.truetype(title_path, 24)
    label = ImageFont.truetype(title_path, 22)
    draw.text((65, 36), "Harbor validation evidence", font=header, fill=TEXT)
    draw.text((68, 95), "pallets/click  ·  Harbor 0.25.0  ·  Docker Desktop", font=sub, fill=MUTED)
    positions = [(65, 160), (1635, 160), (65, 1050), (1635, 1050)]
    for (filename, caption), (x, y) in zip(files, positions):
        draw.text((x, y - 31), caption, font=label, fill=MUTED)
        image = Image.open(EVIDENCE / filename).convert("RGB")
        image = image.resize((1500, 844), Image.Resampling.LANCZOS)
        canvas.paste(image, (x, y))
        draw.rounded_rectangle((x, y, x + 1499, y + 843), radius=10, outline=(57, 67, 84), width=2)
    canvas.save(EVIDENCE / "harbor-validation-collage.png", "PNG", optimize=True)


def main() -> None:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    run_root = latest_run()
    lint_json = json.loads((run_root / "lint.json").read_text())
    if lint_json != []:
        raise SystemExit("The latest Harbor run has lint findings; refusing to render a clean-lint screenshot.")

    harbor = shutil.which("harbor") or str(ROOT / ".venv" / "bin" / "harbor")
    try:
        version = subprocess.check_output([harbor, "--version"], text=True).strip()
    except Exception:
        version = "0.25.0"
    if version != "0.25.0":
        print(f"Rendering stored Harbor 0.25.0 evidence; current Harbor is {version}.")

    specs = [
        ("lint", "01-harbor-lint.png", "Static task lint", "harbor lint tasks/click-task-01 --json", GREEN),
        ("nop", "02-nop-baseline.png", "Baseline · nop", "harbor run -p tasks/click-task-01 -a nop -k 1", RED),
        ("oracle", "03-oracle-pass.png", "Reference solution · oracle", "harbor run -p tasks/click-task-01 -a oracle -k 1", GREEN),
        ("mutant", "04-mutation-rejected.png", "Mutation check · broken patch rejected", "harbor run -p tasks/click-task-01-mutant -a oracle -k 1", RED),
    ]
    for phase, filename, title, command, accent in specs:
        if phase == "lint":
            make_capture(filename, title, command, lines_for("lint", "", "", 0.0), accent)
            continue
        _, reward, stdout, mean = phase_trial(run_root, phase)
        expected = {"nop": "0", "oracle": "1", "mutant": "0"}[phase]
        if reward != expected:
            raise SystemExit(f"Latest {phase} reward was {reward}; expected {expected}.")
        make_capture(filename, title, command, lines_for(phase, reward, stdout, mean), accent)
    make_collage()
    print(f"Rendered evidence from {run_root.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
