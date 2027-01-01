"""Look up audited theorems and replay the modules needed for a selection."""
import argparse
from dataclasses import dataclass
from pathlib import Path
import re
from hashlib import sha256
import sys
import tempfile

import audit

BASE = Path(__file__).resolve().parent
DEFAULT_LEAN = Path.home() / "repos/vepo-research/VII - Lean/lean"


@dataclass(frozen=True)
class Entry:
    module: str
    line: int
    name: str

    def label(self):
        return f"{self.name}  Proofs/{self.module}.lean:{self.line}"


class Library:
    """Use the same source conventions and declaration inventory as audit.py."""

    def __init__(self, root):
        self.root = root
        order, names = audit.inventory(root)
        self.order = order
        self.imports = {}
        self.entries = {}
        self.digests = {}
        for path in sorted(root.glob("*.lean")):
            module = path.stem
            stack = []
            imports = []
            src = path.read_bytes()
            self.digests[path.name] = sha256(src).digest()
            for number, line in enumerate(src.decode().splitlines(), 1):
                if line.startswith("import "):
                    token = line.split()[1]
                    if token != "Std":
                        imports.append(token)
                elif line.startswith("namespace "):
                    stack.append(line.split()[1])
                elif line.startswith("end "):
                    stack.pop()
                elif line.startswith("theorem "):
                    name = ".".join([*stack, line.split()[1]])
                    self.entries[name] = Entry(module, number, name)
            self.imports[module] = imports
        if list(self.entries) != names or set(self.imports) != set(order):
            raise ValueError("Inventory mismatch or missing imported module")
        if not (root / "lean-toolchain").is_file():
            raise ValueError("Missing lean-toolchain")
        self.digests["lean-toolchain"] = sha256((root / "lean-toolchain").read_bytes()).digest()

    def find(self, term):
        term = term.casefold()
        return [e for e in self.entries.values()
                if term in e.name.casefold() or term in e.module.casefold()]

    def resolve(self, name):
        if name in self.entries:
            return self.entries[name]
        hits = [e for n, e in self.entries.items() if n.endswith("." + name)]
        if len(hits) == 1:
            return hits[0]
        if not hits:
            raise ValueError(f"No theorem named {name!r}. Try the find command.")
        examples = "\n".join(e.label() for e in hits[:8])
        raise ValueError(f"{len(hits)} matches for {name!r}. Use a full name.\n{examples}")

    def plan(self, names):
        if not names:
            raise ValueError("Select at least one theorem")
        pending = [self.resolve(name).module for name in names]
        needed = set()
        while pending:
            module = pending.pop()
            if module not in needed:
                needed.add(module)
                pending.extend(self.imports[module])
        return [m for m in self.order if m in needed]

    def check(self, names, lean):
        modules = self.plan(names)
        with tempfile.TemporaryDirectory(prefix="library-slice-") as folder:
            target = Path(folder)
            for filename in ["lean-toolchain", *(m + ".lean" for m in modules)]:
                src = (self.root / filename).read_bytes()
                if sha256(src).digest() != self.digests[filename]:
                    raise ValueError(f"{filename} changed after lookup")
                (target / filename).write_bytes(src)
            # Recompute the inventory in isolation and audit all imported declarations.
            order, exports = audit.inventory(target)
            if set(modules) != set(order) or any(self.resolve(n).name not in exports for n in names):
                raise ValueError("The requested slice changed during extraction")
            audit.audit(target, str(lean))


def main():
    if not __debug__:
        sys.exit("Run with Python assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proofs", type=Path, default=BASE / "Proofs")
    parser.add_argument("--lean", type=Path, default=DEFAULT_LEAN)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("find", help="match module or theorem substrings").add_argument("term")
    for verb, help_text in [("plan", "list the import closure in build order"),
                            ("check", "replay the import closure in a fresh directory")]:
        sub.add_parser(verb, help=help_text).add_argument("names", nargs="+")
    args = parser.parse_args()
    try:
        lib = Library(args.proofs.resolve())
        if args.action == "find":
            hits = lib.find(args.term)
            if not hits:
                parser.error(f"No matches for {args.term!r}")
            for entry in hits:
                print(entry.label())
            return
        for name in args.names:
            print(lib.resolve(name).label(), flush=True)
        if args.action == "check":
            lib.check(args.names, args.lean)
        else:
            for module in lib.plan(args.names):
                print(module)
    except (ValueError, OSError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
