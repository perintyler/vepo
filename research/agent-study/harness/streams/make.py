import ast
import hashlib
import json
import shutil
from pathlib import Path

S = Path(__file__).resolve().parent
base = S.parent / "replication/cases/i3/public"
cases = {
    "chunked": ("func(range(5),2)", [[0, 1], [2, 3], [4]]),
    "difference": ("func([3,5,4])", [3, 2, -1]),
    "interleave": ("func([1,2],[3,4])", [1, 3, 2, 4]),
    "adjacent": (
        "func(lambda x:x==1,range(4))",
        [(True, 0), (True, 1), (True, 2), (False, 3)],
    ),
    "repeat_each": ("func([1,2],2)", [1, 1, 2, 2]),
    "strip": ("func([0,1,0,2,0], lambda x:x==0)", [1, 0, 2]),
    "intersperse": ("func('.', [1,2,3])", [1, ".", 2, ".", 3]),
    "padded": ("func([1,2], 9, 4)", [1, 2, 9, 9]),
}
for fn, (ex, want) in cases.items():
    d = S / "cases" / fn
    if d.exists():
        continue
    public = d / "public"
    public.mkdir(exist_ok=False, parents=True)
    shutil.copytree(base / "more_itertools", public / "more_itertools")
    shutil.copyfile(base / "LICENSE", public / "LICENSE")
    target = "more_itertools/more.py"
    tree = ast.parse((public / target).read_text())
    (node,) = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == fn]
    assert ast.get_docstring(node, clean=False)
    node.body = node.body[:1]
    h = hashlib.sha256(ast.dump(tree).encode()).hexdigest()
    check = (
        (S / "smoke.py")
        .read_text()
        .replace("FUNCTION", fn)
        .replace("STRUCTURE", h)
        .replace("SMOKE", ex)
        .replace("EXPECTED", repr(want))
    )
    (public / "check.py").write_text(check)
    prompt = f"Port more_itertools.{fn} to an implementation whose body works without package helpers or imports. Use just builtins, arguments (including existing defaults) and nested helpers. Change only the body of {fn}. Preserve signature and docstring, outputs, lazy input consumption, callback order and validation type and timing on documented inputs, including one-shot generators. Internal iterator type and exception messages may differ. Do not use reflection or dynamic evaluation."
    (d / "task.json").write_text(
        json.dumps(
            dict(
                repo="more-itertools",
                target=target,
                revision="4aeb4338ae1407d8da9723e86da99efeb446f719",
                prompt=prompt,
                category="refactoring",
            ),
            indent=2,
        )
    )
