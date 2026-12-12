#!/usr/bin/env python3
"""Run every rad-repo regression test without external dependencies."""

import subprocess
import sys
from pathlib import Path

TEST_DIR = Path(__file__).resolve().parent
tests = sorted(TEST_DIR.glob("test_*.py"))

skipped = 0
for test in tests:
    if test.name == "test_standalone_mirror.py" and not (TEST_DIR.parents[3] / "skills/.curated/rad-repo").exists():
        skipped += 1
        print("SKIP: standalone mirror absent")
        continue
    print(f"==> {test.name}", flush=True)
    result = subprocess.run([sys.executable, str(test)])
    if result.returncode:
        raise SystemExit(result.returncode)

print(f"{len(tests)-skipped} passed, {skipped} skipped")
