#!/usr/bin/env python3
"""Recompute canonical numerical results used in the book."""
from __future__ import annotations
import json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "tests" / "numerical_cases.json"
CONST = dict(pi=math.pi, sqrt=math.sqrt, eps0=8.8541878128e-12,
             mu0=1.25663706212e-6, k_e=8.987551787368176e9)
failed = 0
for c in json.loads(CASES.read_text()):
    value = eval(c["expr"], {"__builtins__": {}}, CONST)  # noqa: S307 - local, fixed file
    expected = c["expected"]
    rel = abs(value - expected) / abs(expected)
    ok = rel <= c.get("tol", 2e-3)
    print(f"{'PASS' if ok else 'FAIL'}  {c['id']:<28} {value:.6g} {c['unit']:<4} rel={rel:.1e}")
    failed += not ok
print(f"\n{'PASS' if not failed else 'FAIL'}: {len(json.loads(CASES.read_text())) - failed}/{len(json.loads(CASES.read_text()))} numerical cases")
sys.exit(1 if failed else 0)
