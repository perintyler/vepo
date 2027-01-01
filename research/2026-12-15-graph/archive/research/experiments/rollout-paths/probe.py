"""Offline route search over directed observations with a bounded retention window."""

import shutil
import sys
import tempfile
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import delta_experiments as examples


def route(start, end, versions, results, retention=1):
    """Require adjacent coexistence plus delivery of earlier writes for retention hops."""
    if type(retention) is not int or retention < 1 or start not in versions or end not in versions:
        raise ValueError("Invalid endpoints or retention")
    blocked = {}

    def accepts(writer, reader):
        observation = results.get((writer, reader), ("unknown", None))
        if observation[0] == "pass":
            return True
        blocked[writer, reader] = observation
        return False

    queue = deque([[start]] if accepts(start, start) else [])
    seen = {(start,)}
    while queue:
        path = queue.popleft()
        if path[-1] == end:
            return path, blocked
        for v in versions:
            state = tuple((path + [v])[-retention:])
            if v == path[-1] or state in seen:
                continue
            if (
                accepts(v, v)
                and all(accepts(w, v) for w in reversed(path[-retention:]))
                and accepts(v, path[-1])
            ):
                seen.add(state)
                queue.append(path + [v])
    return None, blocked


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as root:
        cli, versions, results = examples.mixed_versions(Path(root).resolve(), shutil.which("vepo"))
        path, _ = route("old", "new", versions, results)
        assert path == list(versions)
        assert route("new", "old", versions, results)[0] == path[::-1]
        assert route("old", "new", ["old", "activate", "new"], results)[0] is None
        assert results["new", "old"] == ("wrong", (125, {"total_cents": 125}, 0))
        for start, end, stale, field in [
            ("old", "new", "prepare", "total"),
            ("new", "old", "activate", "total_cents"),
        ]:
            delayed, reasons = route(start, end, versions, results, retention=2)
            assert delayed is None and reasons[stale, end] == ("wrong", (125, {field: 125}, 0))
            print("Delayed record blocks", start, "to", end, reasons[stale, end])

        incomplete = results.copy()
        del incomplete["activate", "activate"]
        missing, reasons = route("old", "new", versions, incomplete)
        assert missing is None and reasons["activate", "activate"][0] == "unknown"

        # An unrelated writer must never warm up a stateful reader.
        cli("fork", versions["prepare"], "stateful")
        cli(
            "edit",
            "stateful",
            "invoice.py",
            "--replace",
            "def read(message):",
            "--with",
            """ready = False
def read(message):
    global ready
    ready = ready or "total_cents" in message
    if not ready:
        return 0""",
        )
        cli("fork", versions["old"], "strict")
        cli(
            "edit",
            "strict",
            "invoice.py",
            "--replace",
            'message.get("total", 0)',
            "--with",
            'message["total"]',
        )
        extra = examples.pins(cli)
        narrow = {"old": extra["strict"], "prepare": extra["stateful"]}
        # Deliver the activating format before the old one to expose shared reader state.
        broad = {"activate": versions["activate"], **narrow, "new": versions["new"]}
        alone = examples.observe_versions(cli, narrow, [125])
        together = examples.observe_versions(cli, broad, [125])
        for edge, observation in alone.items():
            assert together[edge] == observation
        for writer in narrow:
            assert alone[writer, "prepare"] == ("wrong", (125, {"total": 125}, 0))
            assert alone[writer, "old"] == ("pass", None)
        for writer in ["activate", "new"]:
            assert together[writer, "old"] == (
                "read exception",
                (125, {"total_cents": 125}, "KeyError"),
            )
            assert together[writer, "prepare"] == ("pass", None)
        assert route("old", "new", broad, together)[0] is None

        cli(
            "edit",
            "prepare",
            "invoice.py",
            "--replace",
            'return message.get("total_cents",',
            "--with",
            'return 0 if message.get("total_cents") == 126 else message.get("total_cents",',
        )
        versions["prepare"] = examples.pins(cli)["prepare"]
        changed = examples.observe_versions(cli, versions, examples.CASES)
        missing, reasons = route("old", "new", versions, changed)
        assert missing is None
        assert reasons["activate", "prepare"] == ("wrong", (126, {"total_cents": 126}, 0))
        print("Observed route:", path, "Blocked after mutation:", reasons["activate", "prepare"])
