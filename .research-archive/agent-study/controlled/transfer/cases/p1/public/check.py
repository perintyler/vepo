"""Check that the submitted reproduction observes the issue in the pinned selector."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from repro import reproduce
except ImportError as error:
    raise SystemExit(f"Add repro.py with reproduce(): {error}")

try:
    reproduce()
except AssertionError as error:
    print(f"Observed failure: {error}")
else:
    raise SystemExit("reproduce() returned normally on the buggy selector")
