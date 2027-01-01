"""Summarize build and parent-operation linkage for this role's native bypass events."""
from collections import Counter
import json
from pathlib import Path
import sys

def summary(run):
    parent_labels = {}
    bypasses = []
    for folder in ("work", "lifecycle"):
        for path in sorted((run / folder / "events").glob("*.jsonl")):
            for line in path.read_bytes().splitlines():
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(event, dict) or event.get("schema") != 1:
                    continue
                kind = event.get("kind")
                if folder == "lifecycle" and kind not in {"save", "slot_bypass"}:
                    continue
                if kind in {"command", "mcp_tool"} and event.get("op_id"):
                    parent_labels[event["op_id"]] = event.get("command") or event.get("tool")
                if kind != "slot_bypass":
                    continue
                stamp = event.get("build", {})
                sha, dirty = stamp.get("sha"), stamp.get("dirty")
                assert isinstance(sha, str) and isinstance(dirty, bool)
                label = sha + ("-dirty" if dirty else "")
                bypasses.append((label, event["surface"], event.get("parent_op_id")))
    counts = Counter((label, surface, parent_labels.get(parent) or "unlinked")
                     for label, surface, parent in bypasses)
    return [{"build": build, "surface": surface, "operation": operation, "count": count}
            for (build, surface, operation), count in sorted(counts.items())]

if __name__ == "__main__":
    print(json.dumps(summary(Path(sys.argv[1])), indent=2))
