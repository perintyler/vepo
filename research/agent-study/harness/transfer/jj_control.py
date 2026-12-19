"""Compare the actual JJ output formats in an isolated disposable repository."""

import subprocess
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as t:
    p = Path(t)

    def jj(*args):
        return subprocess.check_output(
            [
                "jj",
                "--config",
                'user.name="Fixture"',
                "--config",
                'user.email="test@example.invalid"',
                "--color",
                "never",
                *args,
            ],
            cwd=t,
            stderr=subprocess.STDOUT,
            text=True,
        )

    jj("git", "init", ".")
    (p / "test data").mkdir()
    names = ["test data/cr-lf.txt", "another fixture", "unicode-β.txt"]
    for f in names:
        (p / f).write_bytes(b"a\n")
    jj("new")
    assert not jj("diff", "--summary").strip()
    for f in names:
        (p / f).write_bytes(b"a\r\n")
    s = jj("status")
    ds = jj("diff", "--summary")
    assert (
        {l for l in s.splitlines() if l.startswith("M ")}
        == set(ds.splitlines())
        == {"M " + f for f in names}
    )
    print(jj("--version") + "status\n" + s + "diff --summary\n" + ds)
