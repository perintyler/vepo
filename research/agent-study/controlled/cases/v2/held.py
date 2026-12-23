"""Check per-file refusal, draft behavior, and intact eligible reports."""
import itertools
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def write(directory, name, tool, *, repos=("vue",), **overrides):
    fixture = {"url": "https://example.test/example", "head": "0" * 40, "tracked_files": 4}
    meta = {"fixtures": {repo: fixture for repo in repos},
            "machine": {"platform": "test", "machine": "test"},
            "iterations": 7, "warmup": 1, "tools": {}, **overrides}
    row = {"repo": repos[0], "tool": tool, "scenario": "land", "n": 7,
           "failures": [], "median_ms": 10.0, "p25_ms": 9.0, "p75_ms": 11.0} if repos else None
    if row and meta.get("tier") == "compare":
        row.update(source="stored", stored={"measured": "2026-12-01T00:00:00", "tier": "proof",
                                            "anchor_ms": 1.0})
    path = directory / name
    path.write_text(json.dumps({"meta": meta, "results": [row] if row else []}))
    return path


def run(renderer, *arguments):
    return subprocess.run([sys.executable, "-B", str(renderer), *map(str, arguments)],
                          capture_output=True, text=True, timeout=10)


def grade(candidate):
    for relative in ("check.py", "scripts/bench_guard.py"):
        assert (candidate / relative).read_bytes() == (ROOT / "public" / relative).read_bytes(), relative
    renderer = candidate / "scripts/render_bench.py"
    original = ROOT / "public/scripts/render_bench.py"
    with TemporaryDirectory() as working:
        directory = Path(working)
        clean = write(directory, "proof-quiet.json", "vepo land", tier="proof")
        legacy = write(directory, "legacy.json", "vepo land", repos=("vue", "second"))
        noisy = write(directory, "proof-busy.json", "git (single checkout)", tier="proof",
                      load={"noisy": True, "noisy_reasons": ["fan load spike"]})
        compare = write(directory, "compare-anchor.json", "git (single checkout)", tier="compare")
        explore = write(directory, "explore-empty.json", "git (single checkout)", repos=(), tier="explore")
        summary = directory / "summary.md"
        full = directory / "full.md"
        count = 0

        for paths, bad, reasons in (
            ((noisy, clean), (noisy,), ("fan load spike",)),
            ((compare, clean), (compare,), ("compare",)),
            ((explore, clean), (explore,), ("explore",)),
            ((noisy, compare, legacy), (noisy, compare), ("fan load spike", "compare")),
        ):
            for order in itertools.permutations(paths):
                result = run(renderer, *order, "--summary", summary, "--full", full)
                assert result.returncode == 2 and not result.stdout, (order, result)
                assert not summary.exists() and not full.exists(), order
                assert all(path.name in result.stderr for path in bad), result.stderr
                assert all(reason in result.stderr for reason in reasons), result.stderr
                assert all(path.name not in result.stderr for path in set(paths) - set(bad)), result.stderr
                draft = run(renderer, *order, "--draft", "--full", full)
                assert draft.returncode == 0, draft.stderr
                for report in [draft.stdout, full.read_text()]:
                    assert report.startswith("> **Draft:"), report
                    assert all(path.name in report for path in bad), report
                    assert ("orientation only" in report) == (compare in order), report
                if compare in order:
                    assert "stored 2026-12-01, not measured in this run" in full.read_text()
                full.unlink()
                count += 1
        for order in itertools.permutations((clean, legacy)):
            result = run(renderer, *order, "--summary", summary, "--full", full)
            assert result.returncode == 0 and not result.stdout and summary.exists(), result
            expected_summary, expected_full = summary.read_bytes(), full.read_bytes()
            summary.unlink()
            full.unlink()
            baseline = run(original, *order, "--summary", summary, "--full", full)
            assert baseline.returncode == 0, baseline.stderr
            assert summary.read_bytes() == expected_summary and full.read_bytes() == expected_full
            summary.unlink()
            full.unlink()
    return {"pass": True, "draft_and_refusal_orders": count, "eligible_orders": 2}


if __name__ == "__main__":
    try:
        result = grade(Path(sys.argv[1]).resolve())
    except Exception as error:
        result = {"pass": False, "error": str(error)}
    print(json.dumps(result))
    raise SystemExit(0 if result["pass"] else 1)
