#!/usr/bin/env python3
"""Check that the table in COVERAGE.md is exactly the data in coverage.json.

    python3 check_table.py
"""
import json
import os
import re
import sys

here = os.path.dirname(os.path.abspath(__file__))
cov = json.load(open(os.path.join(here, "coverage.json")))
md = open(os.path.join(here, "COVERAGE.md")).read()

pat = re.compile(r"^\| ([\d,]+) \| (\S+) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| (\S+) \|$")
got = []
for line in md.splitlines():
    m = pat.match(line.strip())
    if m:
        got.append(([int(x) for x in m.group(1).split(",")], m.group(2),
                    [int(x) for x in m.group(3).split(",")],
                    int(m.group(4).replace(",", "")),
                    int(m.group(5).replace(",", "")),
                    int(m.group(6).replace(",", "")), m.group(7)))
want = [(s["profile"], s["kinds"], s["t"], s["rows"],
         s["checkpoint_1121"].get("CERTIFIED", 0), s["open_1128"], s["class"])
        for s in cov["strata"]]
bad = 0
if len(got) != len(want):
    print("row count %d != %d" % (len(got), len(want)))
    bad += 1
for g, w in zip(got, want):
    if g != w:
        print("MISMATCH\n  md   %s\n  json %s" % (g, w))
        bad += 1
print("table rows: %d, mismatches: %d" % (len(got), bad))
sys.exit(1 if bad else 0)
