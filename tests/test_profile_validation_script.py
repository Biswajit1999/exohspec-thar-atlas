"""Run the public synthetic profile checks in the normal CI suite."""

import subprocess
import sys
from pathlib import Path


def test_profile_validation_synthetic_checks():
    script = Path(__file__).resolve().parents[1] / "scripts" / "test_profile_validation.py"
    subprocess.run([sys.executable, str(script)], check=True)
