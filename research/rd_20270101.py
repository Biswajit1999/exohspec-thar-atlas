#!/usr/bin/env python3
"""Candidate crowding in normalized detector coordinates

Calculate nearest-neighbour distances between the retained 120 s emission-feature candidates, and identify the closest pairs without converting to pixels or assigning wavelengths.
Boundary: The published candidate list is selected, not a complete line catalogue. Normalized x/y are not necessarily isotropic physical coordinates; distance is only a display metric.

Run from any directory: python research/rd_20270101.py
Prints JSON; requires only the Python standard library.
"""
import csv
import hashlib
import io
import json
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "data/derived/measured-line-candidates-120s.csv"
EXPECTED_GIT_BLOB = "b861f66bfd0c3de6ec9772bfc369c29cbfd377d7"
payload = (ROOT / SOURCE).read_bytes()
blob = hashlib.sha1(f"blob {len(payload)}\0".encode() + payload).hexdigest()
if blob != EXPECTED_GIT_BLOB:
    raise SystemExit(f"Input revision mismatch: {blob} != {EXPECTED_GIT_BLOB}")
raw = payload.decode("utf-8-sig")

def read_csv():
    return list(csv.DictReader(io.StringIO(raw)))

def read_json():
    return json.loads(raw)

r=read_csv()
p=[(x["feature_id"],float(x["normalized_x"]),float(x["normalized_y"])) for x in r]
assert len(p)>1 and len({x[0] for x in p})==len(p)
out=[]
for k,x,y in p:
    dist,near=min((math.hypot(x-a,y-b),m) for m,a,b in p if m!=k)
    out.append([k,near,round(dist,6)])
out.sort(key=lambda t:t[2])
headline=f"{len(p)} retained candidates; closest normalized-coordinate separation {out[0][2]:.6f}. Median nearest-neighbour separation {statistics.median(r[2] for r in out):.6f}."

columns = ["Feature","Nearest feature","Normalized separation"]
assert out and all(len(r) == len(columns) for r in out)
result = {
    "input": SOURCE,
    "input_git_blob": blob,
    "input_sha256": hashlib.sha256(payload).hexdigest(),
    "question": "Candidate crowding in normalized detector coordinates",
    "method": "Calculate nearest-neighbour distances between the retained 120 s emission-feature candidates, and identify the closest pairs without converting to pixels or assigning wavelengths.",
    "headline": headline,
    "columns": columns,
    "rows": out,
    "boundary": "The published candidate list is selected, not a complete line catalogue. Normalized x/y are not necessarily isotropic physical coordinates; distance is only a display metric.",
}
print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
