#!/bin/bash
set -eu
python - <<'PY'
from pathlib import Path

path = Path('/workspace/click/src/click/types.py')
text = path.read_text()
old = '''        else:
            incomplete = incomplete.lower()
            matched = (c for c in str_choices if c.lower().startswith(incomplete))'''
new = '''        else:
            incomplete = incomplete.casefold()
            matched = (c for c in str_choices if c.casefold().startswith(incomplete))'''
if old not in text:
    raise SystemExit('Could not find the expected Choice.shell_complete implementation')
path.write_text(text.replace(old, new, 1))
PY
