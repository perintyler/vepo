"""Compare an exact integrated Slot with sequential local patch application."""
import hashlib
import json
from pathlib import Path
import stat
import subprocess
from tempfile import TemporaryDirectory

repo = Path.cwd()
base = "2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c"
outbox = Path(__file__).resolve().parents[2] / "Outbox"
patches = [
    "20261219T074925Z-live-slot-revision-v2.patch",
    "20261219T075145Z-check-metrics-v2.patch",
    "20261219T080130Z-orphan-sync-v2.patch",
    "20261219T080325Z-mcp-save-attribution.patch",
    "20261219T081300Z-test-slot-env-v2.patch",
    "20261219T082435Z-mcp-checkpoint-timeout.patch",
]
paths = subprocess.check_output(["git", "diff", "--name-only", base], cwd=repo,
                                text=True).splitlines()
with TemporaryDirectory(prefix="vfr-integration-compare-") as root:
    temp = Path(root)
    for name in paths:
        file = temp / name
        file.parent.mkdir(parents=True, exist_ok=True)
        permissions = subprocess.check_output(["git", "ls-tree", base, "--", name],
                                              cwd=repo, text=True).split()[0]
        assert permissions in {"100644", "100755"}, permissions
        file.write_bytes(subprocess.check_output(["git", "show", f"{base}:{name}"], cwd=repo))
        file.chmod(int(permissions, 8) & 0o777)
    for patch in patches:
        subprocess.run(["git", "apply", "--check", outbox / patch], cwd=temp, check=True)
        subprocess.run(["git", "apply", outbox / patch], cwd=temp, check=True)
    populated = sorted(str(path.relative_to(temp)) for path in temp.rglob("*") if path.is_file())
    assert populated == sorted(paths)
    files = {}
    for name in paths:
        rebuilt = temp / name
        composed = repo / name
        assert rebuilt.read_bytes() == composed.read_bytes(), name
        executable = bool(rebuilt.stat().st_mode & stat.S_IXUSR)
        assert executable == bool(composed.stat().st_mode & stat.S_IXUSR), name
        files[name] = {"executable": executable, "sha256": hashlib.sha256(rebuilt.read_bytes()).hexdigest()}
    print(json.dumps({"files_checked": len(files), "files": files}, indent=2))
