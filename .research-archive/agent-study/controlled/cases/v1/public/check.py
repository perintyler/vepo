"""Exit zero when the submitted reproduction demonstrates the current bug."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from repro import reproduce

    try:
        reproduce()
    except AssertionError as error:
        print(f"Observed failure: {error}")
    else:
        raise SystemExit("reproduce() returned normally on the buggy renderer")
except (ImportError, AttributeError) as error:
    raise SystemExit(f"Add repro.py with reproduce(): {error}")
