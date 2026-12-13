#!/usr/bin/env python3
"""Smoke test for layer_check.py: 'bad' fixture must trigger the key rules, 'good' must be clean."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCANNER = HERE.parent / "taf-architect" / "scripts" / "layer_check.py"


def run(fixture, *extra):
    out = subprocess.run([sys.executable, str(SCANNER), str(HERE / "fixtures" / fixture), "--format", "json", *extra],
                         capture_output=True, text=True, check=True).stdout
    return {f["rule"] for f in json.loads(out)["findings"]}


bad = run("bad", "--domain-terms", "discount")
expected = {"LAYER_UPWARD", "TOOL_IN_TESTS", "TOOL_CALL_IN_TESTS", "TOOL_IN_BUSINESS", "TOOL_CALL_IN_BUSINESS",
            "FIXED_SLEEP", "HARDCODED_URL", "HARDCODED_DATE", "BRITTLE_LOCATOR", "NO_ASSERTION", "DOMAIN_IN_CORE"}
missing = expected - bad
good = run("good", "--domain-terms", "order,product")

ok = not missing and not good
print(f"bad fixture rules: {sorted(bad)}")
print(f"missing in bad:    {sorted(missing) or 'none'}")
print(f"good fixture:      {sorted(good) or 'clean'}")
print("SELFTEST", "PASSED" if ok else "FAILED")
sys.exit(0 if ok else 1)
