#!/usr/bin/env bash
# Packages taf-architect/ into dist/taf-architect.skill (zip with the skill folder at the top level).
set -euo pipefail
cd "$(dirname "$0")"
python3 tests/selftest.py
mkdir -p dist
python3 - <<'PY'
import os, zipfile
with zipfile.ZipFile("dist/taf-architect.skill", "w", zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk("taf-architect"):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__" and not d.startswith("."))
        for f in sorted(files):
            if f.startswith(".") or f.endswith(".pyc"):
                continue
            z.write(os.path.join(root, f))
print("built dist/taf-architect.skill")
PY
cp dist/taf-architect.skill taf-architect.skill
