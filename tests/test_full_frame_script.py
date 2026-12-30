"""Exercise the private-archive algorithm on public synthetic fixtures."""

import subprocess
import sys
from pathlib import Path


def test_full_frame_synthetic_checks():
    script = Path(__file__).resolve().parents[1] / "scripts" / "test_full_frame_repeatability.py"
    subprocess.run([sys.executable, str(script)], check=True)
