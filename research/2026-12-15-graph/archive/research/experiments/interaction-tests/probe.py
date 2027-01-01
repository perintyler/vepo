"""Exercise the same comparator and replay validator as the Vepo experiment."""

import shutil
import sys
import tempfile
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import delta_experiments as examples


def require_unknown(fn, *args):
    try:
        fn(*args)
    except examples.Inconclusive:
        return
    raise AssertionError("Insufficient evidence accepted")


if __name__ == "__main__":
    outputs = {"type": (1, 1, 1, True), "A": (1, True, 1, 2), "B": (1, 1, 2, 2)}
    assert list(examples.interaction_inputs(outputs, outputs.get)) == [("type", outputs["type"])]
    runs = iter([(1, 1, 1, 2), (1, 1, 1, 3)])
    require_unknown(list, examples.interaction_inputs([0], lambda x: next(runs)))
    with tempfile.TemporaryDirectory() as root:
        report, base, impl, example, logs = examples.interaction(
            Path(root).resolve(), shutil.which("vepo")
        )
        for fault in [
            "other source",
            "mismatched source",
            "duplicate",
            "missing",
            "wrong ID",
            "setup",
            "missing base",
            "copied base",
            "reused log",
            "false exit",
            "candidates",
        ]:
            altered = deepcopy(report)
            rows = altered["matrix"]
            if fault == "other source":
                for row in rows:
                    row["test_source_delta_id"] = impl["B"]
            elif fault == "mismatched source":
                rows.append(dict(rows[0], test_source_delta_id=impl["B"]))
            elif fault == "duplicate":
                rows.append(rows[0])
            elif fault == "missing":
                rows.pop()
            elif fault == "wrong ID":
                rows[1]["impl_delta_id"] = "different"
            elif fault == "missing base":
                del rows[0]["impl_delta_id"]
            elif fault == "copied base":
                rows[0]["impl_delta_id"] = impl["A"]
            elif fault == "reused log":
                rows[0]["log_id"] = rows[1]["log_id"]
            elif fault == "false exit":
                rows[1]["exit_code"] = False
            elif fault == "candidates":
                altered["candidates"].pop()
            else:
                rows[-1]["outcome"] = "setup_or_compile_error"
            require_unknown(examples.validate_replay, altered, base, impl, example, logs)

        def unrelated(log_id):
            if log_id == report["matrix"][-1]["log_id"]:
                return dict(logs(log_id), chunk="other failure\n")
            return logs(log_id)

        require_unknown(examples.validate_replay, report, base, impl, example, unrelated)
        require_unknown(
            examples.validate_replay,
            report,
            base,
            impl,
            example,
            lambda ident: dict(logs(ident), log_id="wrong"),
        )

    with tempfile.TemporaryDirectory() as root:
        cli = examples.fixture(
            Path(root).resolve(),
            shutil.which("vepo"),
            {
                "quantity.py": """calls = []
def quantity(value):
    calls.append(value)
    return 10 if len(calls) == 1 else None
""",
            },
        )
        assert not list(
            examples.interaction_inputs(
                [0, 1, None], lambda x: examples.observe_quantity(cli, ["old"] * 4, x)
            )
        )
        cli("edit", "old", "quantity.py", "--replace", "calls = []", "--with", "raise ValueError()")
        require_unknown(examples.observe_quantity, cli, ["old"], None)
    print("Rejected missing, unstable and unrelated evidence")
