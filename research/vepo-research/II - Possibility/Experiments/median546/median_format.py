"""Optional inert formatter checks for the pinned byte-median experiment."""

from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from attachment_check import ROOT, SOURCE
from migration_check import require


def check(variants, path, image):
    exe = subprocess.check_output(["rustup", "which", "rustfmt"], text=True).strip()
    require(sha256(Path(exe).read_bytes()).hexdigest() ==
            "c62df63e460313be5b330d02ee95735fb170f5e57f7211606bc145ce3c09f9a5")
    source_bytes = emitted = 0

    def run(files, local):
        nonlocal source_bytes, emitted
        source_bytes += sum(map(len, files.values()))
        require(source_bytes < 40 * 1024**2)
        with TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
            folder = Path(tmp).resolve()
            cfg = folder / "rustfmt.toml"
            cfg.write_bytes(b"")
            for p, buf in files.items():
                require(SOURCE.fullmatch(p) and re.fullmatch("[a-zA-Z0-9._/-]+", p))
                require(".." not in Path(p).parts and buf)
                require(all(r.group(1) == b'"linux.rs"' for r in
                            re.finditer(rb'#\s*\[\s*path\s*=\s*([^\]]+)\]', buf)))
                require(not re.search(rb'#\s*\[\s*cfg_attr[^\]]*\bpath\s*=', buf))
                q = folder / p
                q.parent.mkdir(parents=True, exist_ok=True)
                q.write_bytes(buf)
            args = sorted(p for p in files if local or ROOT.fullmatch(p))
            require(args)
            options = ["--config", "skip_children=true"] if local else []
            z = subprocess.run([exe, "--edition", "2021", "--emit", "stdout",
                                "--config-path", cfg, "--color", "never", *options, *args],
                               cwd=folder, capture_output=True, timeout=60)
            emitted += len(z.stdout) + len(z.stderr)
            require(emitted < 80 * 1024**2 and z.returncode in (0, 1))
            names = re.findall(rb'(?m)^' + re.escape(bytes(folder)) +
                               rb'/(crates/[A-Za-z0-9._/-]+\.rs):$', z.stdout)
            return z.returncode == 0 and {p.decode() for p in names} == files.keys()

    for buf, ok in variants:
        require(run({path: buf}, True) == ok)
    return dict(projections=len(variants), batch=run(image, True), recursive=run(image, False))
