"""Fixed queues of independent patches for queue_bench.py. One file per Delta."""

import shutil
from pathlib import Path

# All four methods receive precisely this order. Lowercase letters are neutral edits.
CASES = {
    "clean4": "abcd",
    "single4": "abXc",
    "single16": "abcdefghijkXlmno",
    "two8": "aXbcdYef",
    "pair8": "abLcdeRf",
    "dependency4": "PXCa",
    "indirect8": "abcMdefg",
    "flake4": "abcd",
    "fixture6": "PCXYAB",
}

# Small independent container refactors. None edits the suite or its thresholds.
CLEANUPS = [
    ("compiler", "var_names = []", "var_names = list()"),
    ("debug", "stack = []", "stack = list()"),
    ("exceptions", "parts = []", "parts = list()"),
    ("ext", "kwargs = []", "kwargs = list()"),
    ("idtracking", "self.refs: t.Dict[str, str] = {}", "self.refs: t.Dict[str, str] = dict()"),
    ("lexer", "balancing_stack: t.List[str] = []", "balancing_stack: t.List[str] = list()"),
    ("loaders", "pieces = []", "pieces = list()"),
    (
        "nodes",
        "storage: t.List[t.Tuple[str, ...]] = []",
        "storage: t.List[t.Tuple[str, ...]] = list()",
    ),
    ("parser", "self._tag_stack: t.List[str] = []", "self._tag_stack: t.List[str] = list()"),
    ("runtime", "buf = []", "buf = list()"),
    ("utils", "result = []", "result = list()"),
    ("visitor", "new_values = []", "new_values = list()"),
    ("nativetypes", "head = list(islice(values, 2))", "head = [*islice(values, 2)]"),
    ("meta", "return codegen.undeclared_identifiers", "return set(codegen.undeclared_identifiers)"),
    (
        "optimizer",
        "return t.cast(nodes.Node, optimizer.visit(node))",
        "result = optimizer.visit(node)\n    return t.cast(nodes.Node, result)",
    ),
]
PATCHES = {
    **dict(zip("abcdefghijklmno", CLEANUPS)),
    "X": ("filters", "return soft_str(s).upper()", "return soft_str(s).lower()"),
    "Y": ("tests", "return value % 2 == 1", "return value % 2 == 0"),
    "M": ("defaults", '"truncate.leeway": 5', '"truncate.leeway": 0'),
    "P": ("tests", "TESTS = {", "BUILTIN_TESTS = {"),
    "C": (
        "defaults",
        "from .tests import TESTS as DEFAULT_TESTS",
        "from .tests import BUILTIN_TESTS as DEFAULT_TESTS",
    ),
    "L": (
        "defaults",
        "# default policies",
        "from types import MappingProxyType\nDEFAULT_NAMESPACE = MappingProxyType(DEFAULT_NAMESPACE)\n\n# default policies",
    ),
    "R": (
        "environment",
        "self.globals = DEFAULT_NAMESPACE.copy()",
        "from copy import copy\n        self.globals = copy(DEFAULT_NAMESPACE)",
    ),
}


def prepare(root: Path, source: Path, case: str):
    """Return label -> (path, new contents). No strategy sees the reference answer."""
    if case == "fixture6":
        files = {
            "provider.py": "def lookup(): return 11\n",
            "caller.py": "import provider\ndef current(): return provider.lookup()\n",
            "tax.py": "RATE = 4\n",
            "fee.py": "FEE = 1\n",
            "a": "0",
            "b": "0",
            "check.py": """import caller, fee, tax
try:
    ok = caller.current() == 11 and tax.RATE == 4 and fee.FEE == 1
except AttributeError:
    ok = False
raise SystemExit(0 if ok else 17)
""",
        }
        for name, data in files.items():
            (root / name).write_text(data)
        return {
            key: (p, files[p].replace(old, new))
            for key, p, old, new in [
                ("P", "provider.py", "lookup", "find"),
                ("C", "caller.py", "lookup", "find"),
                ("X", "tax.py", "4", "5"),
                ("Y", "fee.py", "1", "2"),
                ("A", "a", "0", "1"),
                ("B", "b", "0", "1"),
            ]
        }
    for folder in ("src", "tests"):
        shutil.copytree(
            source / folder, root / folder, ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
        )
    shutil.copyfile(source / "pyproject.toml", root / "pyproject.toml")
    if case == "flake4":
        (root / "tests/test_scheduled_flake.py").write_text(
            'import os\n\ndef test_scheduled_flake():\n    assert os.environ["SCHEDULED_FLAKE"] == "0"\n'
        )
    edits = {}
    for label in CASES[case]:
        module, before, after = PATCHES[label]
        path = f"src/jinja2/{module}.py"
        original = (root / path).read_text()
        if original.count(before) != 1:
            raise ValueError((module, before, original.count(before)))
        edits[label] = (path, original.replace(before, after))
    if len({p for p, _ in edits.values()}) != len(edits):
        raise ValueError("Patches must have independent paths")
    return edits
