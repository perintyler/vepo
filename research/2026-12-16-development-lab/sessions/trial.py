"""Run with python3 trial.py. All sessions, instructions and files are synthetic."""
import json
from copy import deepcopy
from hashlib import sha256

PATH = "reports.ini"
KEY = "pdf.embed_fonts"
FIRST, SECOND, REVISION = "report/7", "report/8", "report/9"
# Only the last field is private. Keep the structured decisions independently.
turns = {
    FIRST: (KEY, False, None, "Fit the email attachment limit."),
    SECOND: (KEY, False, FIRST, "The limit was lifted. Test the printer's installed fonts."),
    REVISION: (KEY, True, SECOND, "Offline readers need embedded fonts."),
    "preview/7": ("preview.embed_fonts", False, None, "Shrink preview images."),
}
jobs = {"worker-a/1": FIRST, "worker-b/1": SECOND}
before = "pdf.embed_fonts=true\npreview.embed_fonts=true\n"
after = "pdf.embed_fonts=false\npreview.embed_fonts=true\n"


def edit(old, new):
    return (PATH, *(sha256(text.encode()).hexdigest() for text in (old, new)))


def finish(job):
    # Either worker can finish first, after the reversal. Stop after that write.
    field, value, _, _ = turns[jobs[job]]
    result = before.replace(field + "=true", field + "=" + str(value).lower())
    return dict(turns=turns, jobs=jobs, head=REVISION, receipt=(job, edit(before, result)))


def explain(log, observed):
    # Query this one exact transition. No fallback to a nearby instruction.
    answer = {"action": "ask"}
    receipt = log.get("receipt")
    if not receipt or observed != edit(before, after) or receipt[1] != observed:
        return answer
    job = receipt[0]
    origin = log["jobs"].get(job)
    turn = log["turns"].get(origin)
    if not turn or turn[:2] != (KEY, False):
        return answer
    answer.update(job=job, origin=origin, why=turn[3])
    link = log["head"]
    chain = []
    while link != origin:
        record = log["turns"].get(link)
        if not record or record[0] != KEY or link in chain:
            return answer
        chain.append(link)
        link = record[2]
    tip = log["turns"][log["head"]]
    answer.update(revisions=chain[::-1], current=log["head"], reason=tip[3],
                  action="restore true" if tip[1] else "keep false")
    return answer


def run():
    observed = edit(before, after)
    baseline = next(k for k in reversed(turns) if turns[k][:2] == (KEY, False))
    print("Synthetic edit", *observed)
    print("Latest matching key and value in both histories", baseline)
    a, b = jobs
    original = finish(a)
    alternate = finish(b)
    assert original["receipt"][1] == alternate["receipt"][1] == observed
    assert baseline == SECOND

    def check(label, log, action, origin=None, observed=observed):
        result = explain(log, observed)
        assert result["action"] == action and result.get("origin") == origin, label
        print(label, json.dumps(result))

    check("Worker A", original, "restore true", FIRST)
    check("Worker B", alternate, "restore true", SECOND)
    assert explain(original, observed)["revisions"] == [SECOND, REVISION]
    earlier = dict(original, head=SECOND, turns={k: turns[k] for k in [FIRST, SECOND]})
    check("Before reversal", earlier, "keep false", FIRST)
    quiet = deepcopy(original)
    del quiet["turns"]["preview/7"]
    assert explain(quiet, observed) == explain(original, observed)
    print("Removing the other session left the entire answer unchanged.")
    check("Different file state", original, "ask", observed=edit(before, after + "# more\n"))
    check("Missing receipt", dict(original, receipt=None), "ask")
    check("Missing assignment", dict(original, jobs={}), "ask")
    for missing in (FIRST, SECOND, REVISION):
        partial = deepcopy(original)
        del partial["turns"][missing]
        check("Missing " + missing, partial, "ask", None if missing == FIRST else FIRST)
    loop = deepcopy(original)
    loop["turns"][SECOND] = (KEY, False, REVISION, None)
    check("Cyclic revisions", loop, "ask", FIRST)
    stripped = dict(original, turns={k: (*v[:3], None) for k, v in turns.items()})
    check("Private text removed", stripped, "restore true", FIRST)
    answer = explain(stripped, observed)
    assert answer["why"] is answer["reason"] is None
    assert all(v[3] not in json.dumps([stripped, answer]) for v in turns.values())
    # A false worker ID still fits the bytes. This should expose a trust limit.
    mislabeled = dict(original, receipt=(b, observed))
    assert mislabeled == alternate
    check("Known error, A mislabeled as B", mislabeled, "restore true", SECOND)


if __name__ == "__main__":
    run()
