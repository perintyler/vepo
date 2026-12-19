import json
from pathlib import Path
import subprocess
import sys
import tempfile


def reproduce():
    renderer = Path(__file__).resolve().parent / "scripts/render_bench.py"
    meta = {
        "tier": "proof",
        "load": None,
        "binary": {"revision": "0123456", "dirty": False},
        "machine": {"cpus": 4, "loadavg_start": [2.5, 1.0, 1.0]},
    }
    with tempfile.TemporaryDirectory() as temporary:
        result = Path(temporary) / "current.json"
        result.write_text(json.dumps({"meta": meta, "results": []}))
        rendered = subprocess.run(
            [sys.executable, "-B", str(renderer), str(result)],
            capture_output=True, text=True, check=False,
        )
    assert rendered.returncode == 0, rendered.stderr
