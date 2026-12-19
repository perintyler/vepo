"""Independent PR67 acceptance check. Does not import the runner, worker or reducer."""

import argparse, hashlib, json, sys, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fixtures import test_identity_oracle, provenance_oracle

if not __debug__:
    raise RuntimeError("assertions required")


def read(p):
    return json.loads(p.read_text())


def digest(b):
    return hashlib.sha256(b).hexdigest()


def key(d):
    return digest(json.dumps(d, sort_keys=True).encode())


def audit(bundle, run, native, original, coordinator=None):
    plan = read(bundle / "plan.json")
    cfg = read(HERE / "pr67.json")
    assert plan["evidence_profile"] == "pr67"
    assert plan["worker"] == digest((HERE / "worker.py").read_bytes())
    assert plan["decision_components"] == {
        name: digest((HERE / name).read_bytes())
        for name in ("policy.py", "verify.py", "transport.py", "analyze.py", "audit.py")
    }
    assert (
        plan["oracle"]
        == digest((HERE / "pr67.py").read_bytes())
        == digest((bundle / "probe.py").read_bytes())
    )
    assert (
        plan["tool"] == (coordinator or cfg["tool"])
        and plan["required"] == cfg["required"]
    )
    assert plan["pins"]["head"] == cfg["head"] and plan["pins"]["base"] == cfg["base"]
    for r in cfg["repairs"]:
        assert (
            digest((bundle / (r + ".patch")).read_bytes())
            == plan["sources"][r]["patch"]
            == digest((HERE / cfg["repairs"][r]).read_bytes())
        )
    # Check independently against the original reviewer submission.
    claim = next(
        c
        for c in map(json.loads, (original / "findings.jsonl").read_text().splitlines())
        if c["id"] == "B1-0"
    )
    repair = claim["finding"]["repair"].splitlines()

    def contract(role):
        return (bundle / "sources" / role / claim["finding"]["path"]).read_text()

    assert contract("head").count(repair[1][1:]) == 1
    assert contract("head").replace(
        repair[1][1:], "\n".join(l[1:] for l in repair[2:5])
    ) == contract("B1")
    assert (
        contract("head").split("#[cfg(test)]")[-1]
        == contract("narrow").split("#[cfg(test)]")[-1]
    )
    for role, meta in plan["sources"].items():
        assert (
            subprocess.check_output(
                [sys.executable, "-IB", HERE.parent / "snapshot.py"],
                cwd=bundle / "sources" / role,
                text=True,
            ).strip()
            == meta["digest"]
        )
    logs = list(map(json.loads, (run / "events.jsonl").read_text().splitlines()))
    assert logs[-1]["event"] == "verdict"
    seen = set()
    nonces = set()
    expected = {
        "base": ["passed", "passed", "failed"],
        "head": ["passed", "inconclusive", "inconclusive"],
        "B1": ["passed", "passed", "inconclusive"],
        "narrow": ["passed", "passed", "failed"],
    }
    timings = {}
    artifacts = {}
    for event in logs:
        if event["event"] != "finished":
            continue
        file = run / (event["id"] + ".json")
        assert event["sha256"] == digest(file.read_bytes()) and not event["error"]
        row = read(file)
        role, i = row["role"], row["attempt"]
        assert (
            row["id"]
            == event["id"]
            == key(dict(plan=key(plan), role=role, attempt=i, timeout=480))
        )
        assert row["nonce"] not in nonces and (role, i) not in seen
        seen.add((role, i))
        nonces.add(row["nonce"])
        assert (
            row["uid"] == 1000
            and row["image"] == plan["image"]
            and row["cold"] == bool(i)
        )
        assert row["worker"] == plan["worker"] and row["oracle"] == plan["oracle"]
        assert row["source"] == row["source_after"] == plan["sources"][role]["digest"]
        pair = (row["binary"], row["test_sha"])
        assert artifacts.setdefault(role, pair) == pair
        commands = row["commands"]
        assert commands[4]["argv"][0] == commands[5]["argv"][0]
        assert commands[4]["argv"][1:] == ["--list", "--format", "terse"]
        assert commands[5]["argv"][1:] == ["--test-threads=2", "--color=never"]
        for index, action in [(2, "build"), (3, "test")]:
            assert commands[index]["argv"] == [
                "cargo",
                action,
                "--offline",
                "--locked",
                "--message-format=json",
                "-p",
                "vepo-cli",
                "--bin",
                "vepo",
            ] + (["--no-run"] if index == 3 else [])

        assert all(c["exit"] == 0 for c in commands[:-1])
        assert commands[-1]["argv"][0].startswith(
            "/work/cold/" if i else "/work/build/"
        )
        assert row["suite"]["sha_after"] == row["test_sha"]
        output = row["suite"]["output"]
        names = read(
            HERE / "fixtures" / ("base.json" if role == "base" else "head.json")
        )
        assert len(names) == (61 if role == "base" else 68)
        assert set(names) == set(row["inventory"])
        lines = output.splitlines()
        for name in names:
            tag = (
                "FAILED"
                if role == "B1"
                and name.endswith("zero_exit_cannot_mask_failures_or_ignored_tests")
                else "ok"
            )
            assert (
                lines.count("test " + name + " ... " + tag)
                + lines.count("test " + name + " - should panic ... " + tag)
                == 1
            ), name
        assert (
            commands[-1]["exit"] == row["suite"]["exit"] == (101 if role == "B1" else 0)
        )
        assert [p["name"] for p in row["probes"]] == ["quiet", "diagnostic", "deleted"]
        for index, (p, status) in enumerate(
            zip(row["probes"], expected[role], strict=True)
        ):
            e = p["evidence"]
            assert (
                e["actual"] == status
                and e["expected"] == ["passed", "passed", "failed"][index]
                and e["tests"] == ["fixture_check"]
                and e["exit"] == (101 if p["name"] == "deleted" else 0)
                and p["ok"] == (status == e["expected"])
            )
            if role == "base":
                assert e["replay"] is None and e["approval_eligible"] is None
            else:
                assert e["replay"] == ([] if status == "inconclusive" else [status])
                assert e["approval_eligible"] is (status == "passed")
                assert e["executable_sha256"] == row["binary"]
        timings[role + str(i)] = [row["startup_ms"], row["wall_ms"]]
    assert seen == {(r, i) for r in expected for i in range(2)}
    summary = read(run / "summary.json")
    assert (
        summary["plan"] == key(plan)
        and summary["confirmed"]
        and summary["accepted"] == ["narrow"]
    )
    assert summary["gates"] == {
        "base": "passed",
        "head": "regression",
        "B1": "suite_failed",
        "narrow": "passed",
    }
    binaries = set()
    for case in ["passing", "neutral", "deleted"]:
        doc = read(native / (case + ".json"))
        binary = doc["tool_identity"]["executable_sha256"]
        binaries.add(binary)
        assert test_identity_oracle.verify_evidence(doc)["ok"]
        assert provenance_oracle.evaluate_evidence(
            doc,
            expected_base=doc["base_oid"],
            expected_head=doc["head_id"],
            expected_tool_sha=binary,
        )["ok"]
        statuses = [r["status"] for r in doc["rows"]]
        assert statuses == (
            ["passed", "failed", "failed", "passed", "passed"]
            if case == "deleted"
            else ["passed"] * 3
        )
        assert doc["approval_eligible"] == (case != "deleted")
    assert len(binaries) == 1
    return dict(
        plan=key(plan),
        native_binary=binaries.pop(),
        native_cases=3,
        executions=len(seen),
        timings_ms=timings,
        claim=claim["id"],
        judge_reported=claim["adjudication"]["repair_verified"],
        independently_verified=False,
        alternative="narrow",
        checked=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle", type=Path)
    p.add_argument("run", type=Path)
    p.add_argument("--native", type=Path, default=HERE / "evidence/native")
    p.add_argument("--original", type=Path, default=HERE / "fixtures")
    p.add_argument("--coordinator-sha256")
    a = p.parse_args()
    print(
        json.dumps(
            audit(a.bundle, a.run, a.native, a.original, a.coordinator_sha256), indent=2
        )
    )
