import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def reproduce():
    selector = Path(__file__).resolve().parent / "scripts/check-select.py"
    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        packages = [
            {"name": "vepo-cli", "manifest_path": str(root / "crates/vepo-cli/Cargo.toml"),
             "dependencies": []},
            {"name": "integration", "manifest_path": str(root / "crates/integration/Cargo.toml"),
             "dependencies": [{"name": "vepo-cli"}]},
        ]
        env = dict(os.environ, CHECK_ALL_FLAG="", CHANGED_PATHS="scripts/vepo-wt",
                   META_JSON=json.dumps({"packages": packages}), ROOT_DIR=str(root))
        output = subprocess.run([sys.executable, "-IB", str(selector)], env=env,
                                capture_output=True, text=True, check=True).stdout.splitlines()
    assert "CLIPPY=vepo-cli" in output, output
    assert "TEST=integration vepo-cli" in output, output
