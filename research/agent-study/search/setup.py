import hashlib
import json
import os
import resource
import subprocess as sp
import time
import uuid
from pathlib import Path

lab = Path(os.environ["LAB"])
base = os.environ["LAB_BASE"]
delta = os.environ["LAB_DELTA"]
path = "crates/vepo-cli/src/review/contract.rs"
old = "d4249efee820f684c1bb0dd5ee65509628da41e5"
clock = time.monotonic


def sha(x):
    return hashlib.sha256(x).hexdigest()


def save(p, x):
    p.write_text(json.dumps(x, indent=2))


def init(root):
    global out, env, tool
    out = root
    env = dict(
        os.environ,
        VEPO_TRACE_LOG=str(root / "trace.jsonl"),
        CARGO_BUILD_JOBS="1",
        CARGO_NET_OFFLINE="true",
    )
    tool = sha((lab / "bin/vepo").read_bytes())


def call(phase, *args, data=None, strict=True, meta=None):
    i = uuid.uuid4().hex[:10]
    t = clock()
    p = sp.run(["vepo", *args], env=env, text=True, input=data, capture_output=True)
    elapsed = clock() - t
    (out / i).write_text(p.stdout)
    (out / (i + ".err")).write_text(p.stderr)
    row = dict(
        run=out.name,
        id=i,
        base=base,
        tool=tool,
        phase=phase,
        args=args,
        start=t,
        seconds=elapsed,
        rc=p.returncode,
        peak_child_rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        meta=meta,
    )
    with (out / "attempts.jsonl").open("a") as f:
        f.write(json.dumps(row) + "\n")
    if strict and p.returncode:
        raise RuntimeError(args, p.stderr[-600:], p.stdout[-500:])
    return p


def read(d):
    return json.loads(call("setup", "read", d, path, "--json").stdout)


def setup():
    name = out.name
    main = read(delta)
    before = sp.check_output(["git", "show", old + ":" + path], text=True)
    src = main["content"]
    assert src == sp.check_output(["git", "show", base + ":" + path], text=True)

    def portion(s):
        return s[s.index("pub fn is_setup") : s.index("pub fn bounded_redacted")]

    bad = src.replace(portion(src), portion(before))
    assert bad != src
    phrase = '        || combined.contains("No such file or directory")\n'
    no = bad.replace(phrase, "")
    guard = "if runner_mutated_inputs || is_setup_or_compile_error(stdout, stderr) {"
    good = no.replace(
        guard,
        """if runner_mutated_inputs
        || is_setup_or_compile_error(stdout, stderr)
        || (actual_tests.total_executed == 0
            && (stdout.contains("No such file or directory")
                || stderr.contains("No such file or directory")))
    {""",
    )
    good = sp.check_output(
        ["rustfmt", "--edition", "2021", "--emit", "stdout"], input=good, text=True
    )
    ids = {}
    for tag, s in [
        ("bug", bad),
        ("noise", src + "\n// Search lab control.\n"),
        ("drop", no),
        (
            "exit",
            no.replace(
                guard,
                guard[:-1]
                + '|| (exit_code != 0 && stderr.contains("No such file or directory")) {',
            ),
        ),
        ("guard", good),
        ("restore", src),
    ]:
        d = name + "-" + tag
        if tag == "noise":
            call("setup", "new", d, "--base", base)
        else:
            call("setup", "fork", main["delta_id"] if tag == "bug" else ids["bug"], d)
        call(
            "setup",
            "edit",
            d,
            "--batch",
            "-",
            data=json.dumps([dict(path=path, content=s)]),
        )
        obj = read(d)
        assert obj["content"] == s
        ids[tag] = obj["delta_id"]
        call("setup", "diff", d)
    save(
        out / "ids.json",
        dict(
            ids=ids,
            history=old,
            base=base,
            anchor=main["delta_id"],
            historical_slice=sha(portion(before).encode()),
        ),
    )


def check():
    p = call("gate", "check", out.name + "-guard", strict=False)
    print("gate", p.returncode, p.stdout[-400:], p.stderr[-300:], flush=True)


if __name__ == "__main__":
    init(lab / "runs" / ("sl-" + uuid.uuid4().hex[:8]))
    out.mkdir()
    print(out, flush=True)
    setup()
    check()
