"""Exercise status, diff, and record behavior without running Git, jj, or Vepo."""
import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
SOURCE = Path("scripts/git_workflow_bench.py")


def load(directory, name):
    spec = importlib.util.spec_from_file_location(name, directory / SOURCE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def status(paths):
    return "\n".join(f"M {path}" for path in paths)


def diff(paths):
    return "\n".join(f"Modified regular file {path}:" for path in paths)


def lane_checks(module, root):
    baseline = ["tests/unix line endings.txt", "fixtures/unicode-β.txt"]
    edits = {"src/example.py", "tests/added.txt"}
    notes = {"edited": "existing edited note", "cold": "existing cold note"}
    notes_original = dict(notes)

    def shell(args, cwd, env):
        assert cwd == root and not env
        return SimpleNamespace(stdout=status(baseline))

    with patch.object(module, "sh", side_effect=shell):
        lane = module.jj_lane("jj", root, {}, [], notes)
    for check, render in ((lane.check_status, status), (lane.check_diff, diff)):
        assert check(render(baseline), set()) is None, "clean JJ output rejected"
        assert check(render([*baseline, *edits]), edits) is None, "real edits plus baseline rejected"
        assert "missing" in check(render(baseline), edits), "real missing edit was ignored"
        assert "extra" in check(render([*baseline, "elsewhere.txt"]), set()), "real extra edit was ignored"
    assert notes == notes_original, "mutated caller notes"
    for key in notes:
        assert notes[key] in lane.notes[key] and notes[key] != lane.notes[key], "missing lane note"

    with patch.object(module, "sh", return_value=SimpleNamespace(stdout="The working copy has no changes.\n")):
        ordinary = module.jj_lane("jj", root, {}, [], notes)
        git = module.git_lane("git", root, {}, [], notes)
    assert ordinary.notes == notes
    assert ordinary.check_status(status(baseline), set()) is not None
    assert git.check_status(f"\tmodified:   {baseline[0]}\n", set()) is not None
    assert git.notes == notes


def record_command(module, root, preexisting):
    edits = [("src/example.py", b"old", b"new"), ("file with spaces.txt", b"old", b"new")]
    seen = []

    def shell(args, cwd, env):
        seen.append(args)
        return SimpleNamespace(stdout=status(preexisting) if args in (["jj", "status"], ["jj", "diff", "--summary"]) else "")

    class Fixture:
        env = {}
        vepo = "vepo"

        def copy(self, name):
            return root / name

        def git(self, cwd, *args):
            return SimpleNamespace(stdout="header\n")

        def v(self, cwd, *args):
            return SimpleNamespace(stdout="initialized\n")

    with (
        patch.object(module.shutil, "which", return_value="jj"),
        patch.object(module, "sh", side_effect=shell),
        patch.object(module, "everyday_edits", return_value=edits),
        patch.object(module, "write_edits"),
        patch.object(module, "TunedGit", return_value=SimpleNamespace(env={}, label="tuned")),
        patch.object(module, "vepo_batch_file", return_value="record-batch.json"),
    ):
        cases = module.scenario_everyday_record(Fixture())
        plans = {case.tool: case.steps({}) for case in cases}
    assert ["jj", "status"] in seen or ["jj", "diff", "--summary"] in seen, "record did not inspect the clean checkout"
    jj = next(case for case in cases if case.tool == "jj")
    step = next(step for step in plans["jj"] if step.label == "commit")
    other = {tool: [step.argv for step in steps] for tool, steps in plans.items() if tool != "jj"}
    return step.argv, jj.note, other


def grade(candidate):
    assert (candidate / "check.py").read_bytes() == (ROOT / "public/check.py").read_bytes()
    module = load(candidate, "candidate")
    pristine = load(ROOT / "public", "pristine")
    root = Path("/benchmark-fixture-with-no-real-commands")
    lane_checks(module, root)
    original_argv, original_note, original_other = record_command(pristine, root, [])
    argv, note, other = record_command(module, root, [])
    assert argv == original_argv and note == original_note and other == original_other
    argv, note, other = record_command(module, root, ["test data/cr-lf.txt", "another fixture"])
    assert argv[:2] == ["jj", "commit"]
    args = list(argv[2:])
    message_index = args.index("-m") if "-m" in args else args.index("--message")
    assert args[message_index + 1] == "record"
    del args[message_index:message_index + 2]
    # Real JJ 0.48.0 verified that the three observed argument forms select exactly these files.
    import json
    paths = ["file with spaces.txt", "src/example.py"]
    assert sorted(item for item in args if item != "--") in (
        paths, ["file:" + path for path in paths], ["root-file:" + json.dumps(path) for path in paths]
    )
    assert note and note != original_note, "missing restricted-record note"
    assert other == original_other
    return {"pass": True, "checked": ["jj_status", "jj_diff", "jj_record", "other_tools"]}


if __name__ == "__main__":
    try:
        result = grade(Path(sys.argv[1]).resolve())
    except Exception as error:
        result = {"pass": False, "error": f"{type(error).__name__}: {error}"}
    print(json.dumps(result))
    raise SystemExit(0 if result["pass"] else 1)
