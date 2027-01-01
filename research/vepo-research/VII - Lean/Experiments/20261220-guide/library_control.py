"""Check the navigation index against the full inventory and exercise a clean slice."""
from pathlib import Path
import re
import sys
import tempfile

from library import BASE, DEFAULT_LEAN, Library


def rejects(action, message):
    try:
        action()
    except ValueError as err:
        assert message in str(err), err
    else:
        raise AssertionError(f"Should have rejected {message}")


def controls(lib, guide):
    entries = lib.entries
    assert lib.resolve("Envelope.full").module == "Observer"
    assert lib.resolve("Tie.movingWinner") == lib.resolve("Envelope.Tie.movingWinner")
    assert lib.find("movingwinner") == [lib.resolve("Envelope.Tie.movingWinner")]
    rejects(lambda: lib.resolve("runLaw"), "matches")
    rejects(lambda: lib.resolve("Absent___xyz"), "No theorem")
    rejects(lambda: lib.plan([]), "at least one")
    routes = re.findall(r"`([A-Z]\w*(?:\.\w+)+)`", guide.read_text())
    assert len(routes) >= 30
    assert set(routes) <= entries.keys(), set(routes) - entries.keys()
    files = {}
    for entry in entries.values():
        if entry.module not in files:
            files[entry.module] = (lib.root / (entry.module + ".lean")).read_text().splitlines()
        declaration = files[entry.module][entry.line - 1].split()
        assert declaration[0] == "theorem" and entry.name.endswith(declaration[1])
    done = set()
    for name in lib.order:
        assert set(lib.imports[name]) <= done
        done.add(name)
    selection = ["Envelope.full", "Joint.reuse"]
    assert set(lib.plan(selection)) == {
        "History", "Envelope", "Cache", "Shared", "Probe", "Tags", "Observer", "Joint"
    }
    with tempfile.TemporaryDirectory(prefix="lookup-") as tmp:
        root = Path(tmp)
        (root / "lean-toolchain").write_text("leanprover/lean4:v4.37.1")
        a, b = root / "A.lean", root / "B.lean"
        a.write_text("import B\ntheorem anchor : True := trivial\n")
        rejects(lambda: Library(root), "missing imported module")
        b.write_text("import A\n")
        rejects(lambda: Library(root), "cycle")
        b.write_text("import Std\n")
        small = Library(root)
        assert small.plan(["anchor"]) == ["B", "A"]
        b.write_text("import Std\n-- changed source\n")
        rejects(lambda: small.check(["anchor"], DEFAULT_LEAN), "changed after lookup")
    lib.check(selection, DEFAULT_LEAN)
    print("source lines", len(entries), "modules", len(lib.order), "guide routes", len(routes))


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run with assertions enabled")
    controls(Library(BASE / "Proofs"), BASE / "GUIDE.md")
