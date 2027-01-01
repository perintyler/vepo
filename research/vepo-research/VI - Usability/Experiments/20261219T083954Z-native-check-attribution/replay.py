"""Run real Vepo check with a bounded Cargo stand-in that emits one native Vepo event."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

fixture = Path(__file__).resolve().parent
outer, child = (Path(s).resolve(strict=True) for s in sys.argv[1:])


def check(revision, test_exit):
    with tempfile.TemporaryDirectory(prefix="vfr-native-check-") as tmp:
        root = Path(tmp).resolve()
        repo = root / "repo"
        repo.mkdir()
        scripts = repo / "scripts"
        scripts.mkdir()
        tooling = repo / "tooling"
        tooling.mkdir()
        events_dir = root / "events"
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("VEPO_", "CHECK_"))}
        env.update(VEPO_DATA_DIR=str(events_dir), VEPO_TRACE_LOG="",
                   VEPO_SKELETON_DIR=str(root/"skeletons"), CHECK_ALL="1",
                   FIXTURE_CLI=str(child), FIXTURE_REPO=str(repo), FIXTURE_EXIT=str(test_exit),
                   GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.test",
                   GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.test")

        def run(*args, payload=None):
            return subprocess.run(args, cwd=repo, env=env, text=True, capture_output=True,
                                  input=payload, timeout=30, check=True).stdout.strip()

        shutil.copyfile(fixture / f"{revision}-check.sh", scripts / "check.sh")
        shutil.copyfile(fixture / "check-select.py", scripts / "check-select.py")
        (repo / "vepo.toml").write_text('check_cmd = "PATH=./tooling:$PATH bash scripts/check.sh"\n')
        stub = tooling / "cargo"
        stub.write_text("""#!/bin/sh
set -eu
case "$1" in
    metadata)
        printf '{"packages":[{"name":"fixture","manifest_path":"%s/Cargo.toml","dependencies":[]}]}\n' "$PWD"
        ;;
    fmt|clippy) ;;
    test)
        (cd "$FIXTURE_REPO" && "$FIXTURE_CLI" status --json >/dev/null)
        python3 -c '
import json, os
from pathlib import Path
base=Path(os.environ["VEPO_DATA_DIR"])/"events"
rows=[json.loads(l) for p in base.glob("*.jsonl") for l in p.read_text().splitlines()]
statuses=[e for e in rows if e.get("command")=="status" and e.get("outcome")=="ok"]
print("FIXTURE " + json.dumps({"native_status_events":len(statuses),"test_event_path":os.environ["VEPO_DATA_DIR"]}))
'
        exit "$FIXTURE_EXIT"
        ;;
    *) exit 97 ;;
esac
""")
        stub.chmod(0o755)
        run("git","init","-q","-b","main")
        run("git","add",".")
        tree = run("git","write-tree")
        head = run("git","commit-tree",tree,payload="native check fixture\n")
        run("git","update-ref","refs/heads/main",head)
        run(outer,"init")
        result = subprocess.run([outer,"check","HEAD"],cwd=repo,env=env,text=True,
                                capture_output=True,timeout=30)
        assert result.returncode == test_exit, (revision,result.returncode,result.stdout,result.stderr)
        fixture_output, = [json.loads(line.removeprefix("FIXTURE "))
                           for line in result.stdout.splitlines() if line.startswith("FIXTURE ")]
        assert fixture_output["native_status_events"] == 1
        stats = json.loads(run(outer,"stats","--all","--json"))
        mixed = [e for e in stats["builds"] if e["dirty"]]
        outside_events = [json.loads(line) for f in (events_dir / "events").glob("*.jsonl")
                          for line in f.read_text().splitlines()]
        statuses = [e for e in outside_events if e.get("command")=="status" and e["outcome"]=="ok"]
        checks = [e for e in outside_events if e.get("command")=="run"]
        assert len(statuses) == (1 if revision == "control" else 0)
        assert bool(mixed) == (revision == "control"), mixed
        assert len(checks) == 1, outside_events
        assert checks[0]["outcome"] == ("command_failed" if test_exit else "ok"), checks
        if revision == "candidate":
            assert not Path(fixture_output["test_event_path"]).exists()
        return {"script":revision,"exit_code":result.returncode,"fixture_status_events":fixture_output["native_status_events"],
                "fixture_status_events_in_caller":len(statuses),"caller_check_events":len(checks),
                "caller_check_outcome":checks[0]["outcome"],
                "mixed_caller_build":bool(mixed)}

for revision, outcome in [("control",0),("candidate",0),("candidate",23)]:
    print(json.dumps(check(revision,outcome)))
