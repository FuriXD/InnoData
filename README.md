# Lumon Harbor Task Factory

An early, reproducible prototype for validating a Harbor coding task against a pinned source snapshot. The repository currently demonstrates one Click task end to end: static lint, a `nop` baseline, the reference solution, and a deliberate mutant.

## What is implemented

- Harbor **0.25.x** task package with a pinned Python image, a separate verifier, and a no-network trial policy.
- A Unicode regression task for Click's case-insensitive `Choice` shell completion.
- A reference solution that uses Unicode case folding, plus a mutant that keeps the broken behavior.
- A single command that runs lint, `nop`, oracle, and mutation gates and checks their reward files.
- High-resolution terminal evidence from the verified Harbor runs.

This is a validation prototype, not the complete five-task, three-repository generator described in the project brief. Automated feature planning, Zod and jsoncpp targets, and five independently generated task packages per repository remain roadmap items.

## Validation task

The task starts from `pallets/click` commit `934813e4d421071a1b3db3973c02fe2721359a6e`. It checks that case-insensitive completion treats `Straße` as matching the prefix `STRASS`, while preserving ordinary ASCII and case-sensitive behavior. The task's Click source snapshot is included under `tasks/click-task-01/environment/click/` with its upstream license.

The independent verifier receives only the Click source package artifact. It checks the submitted code from a separate container, so it cannot rely on mutable verifier files in the agent workspace.

## Run it

Requirements: macOS or Linux, Docker, Python 3.12, `uv`, and Git.

```bash
uv venv .venv
uv pip install --python .venv/bin/python 'harbor==0.25.*'
source .venv/bin/activate
./scripts/validate.sh
```

The script writes timestamped Harbor jobs under `runs/` and stops if the expected lint or reward gate fails. It keeps the generated Docker environments for inspection.

Expected result:

| Gate | Expected reward |
| --- | ---: |
| `harbor lint` | clean |
| `nop` on baseline | 0.0 |
| oracle reference patch | 1.0 |
| oracle on mutant patch | 0.0 |

## Evidence

The images in `assets/evidence/` are slide-sized terminal-style renders of the actual Harbor commands, verifier output, and reward files. They are rendered evidence, not native macOS window captures.

## Demo video

[Watch the silent, captioned 28-second demo](demo/lumon-harbor-task-factory.mp4). Rebuild it with `python scripts/render_evidence.py` followed by `python scripts/create_demo_video.py` after installing `requirements-demo.txt`.

## Project status

This public repository is an initial project handoff. The current working vertical is one pinned Click task and its validation gate; it does not yet claim the broader task-generation scope in the brief.
