"""A later clean result must not hide an earlier noisy result for the same repo."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


with TemporaryDirectory() as temporary:
    paths = []
    for name, noisy in (("busy.json", True), ("quiet.json", False)):
        path = Path(temporary) / name
        meta = {"fixtures": {"demo": {"tracked_files": 1}}, "tier": "proof",
                "load": {"noisy": noisy, "noisy_reasons": ["high start load"] if noisy else []}}
        path.write_text(json.dumps({"meta": meta, "results": []}))
        paths.append(str(path))
    renderer = Path(__file__).resolve().parent / "scripts/render_bench.py"
    result = subprocess.run([sys.executable, "-B", str(renderer), *paths],
                            capture_output=True, text=True, timeout=10)
    assert result.returncode == 2, f"expected exit 2, got {result.returncode}: {result.stderr}"
    assert result.stdout == "" and "busy.json" in result.stderr, result
    print("The noisy result is refused even when the quiet result comes last.")
