"""Use only one side at a time. No paired execution."""
import hashlib
import json

from fixture import CASES, JITTER, ROOT, config, receive, send


def observe(branch):
    gaps, keep = config(branch)
    # Probe each age in a fresh receiver, independent of the sender schedule.
    expiry = next(age for age in range(1, 101) if len(receive(keep, [0, age])) == 2)
    latest = max((send(gaps, j), j) for j in JITTER)
    return dict(first_readmission=expiry, latest_send=latest[0], jitter=latest[1])


def predict():
    inputs = [ROOT / name for name in ("fixture.py", "predict.py", "check.py")]
    inputs += sorted(ROOT.glob("*/*.json"))
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in inputs}
    single = {name: observe(name) for name in ("base", "shorter", *CASES)}
    for row in single.values():
        assert row["latest_send"][-1] < row["first_readmission"]
    threshold = single["shorter"]["first_readmission"]
    pairs = {}
    for branch in CASES:
        row = single[branch]
        margin = threshold - row["latest_send"][-1]
        pairs[branch] = dict(slack_ticks=margin, duplicate=margin <= 0,
                             jitter_to_check=row["jitter"])
    return json.dumps(dict(inputs=hashes, isolated=single, paired_predictions=pairs),
                      sort_keys=True, indent=2) + "\n"


if __name__ == "__main__":
    print(predict(), end="")
