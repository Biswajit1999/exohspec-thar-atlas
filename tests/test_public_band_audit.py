"""Regression tests of the openly reproducible detector-band audit."""
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_public_band_audit():
    audit = runpy.run_path(str(ROOT / "scripts/analyse_public_band.py"))["audit"]
    data = json.loads((ROOT / "web/data/spectrum-profiles.json").read_text())
    result = audit(data)
    assert result["n_bins"] == 900
    assert result["profiles"][3]["equal_to_hdr_at_exported_precision"] == 899
    assert result["profiles"][3]["display_capped_bins"] == 2
    assert len(result["hdr_vs_180s_changed_bins"]) == 1
    assert abs(result["hdr_vs_180s_changed_bins"][0]["difference"] - .001032) < 1e-12
