"""Run a synthetic review with no repository access or external programs."""
from itertools import combinations
from pathlib import Path
import json
import sqlite3

DOMAIN = (-1, 0, 1, 2, 3)
CORE = ("raw", "cap", "clamp", "floor")
PUBLIC = "impl@1/norm"
COPY = "withCopy@1/preview"
ACTIVE = """
 SELECT * FROM assertion a
 WHERE a.valid<=:v AND a.recorded<=:k
 AND NOT EXISTS (SELECT 1 FROM defeat d WHERE d.target=a.id
                     AND d.valid<=:v AND d.recorded<=:k)
"""
def factor(lower, upper):
    def apply(x):
        if lower:
            x = max(0, x)
        if upper:
            x = min(1, x)
        return x
    return apply


FUNCS = {name:factor(bool(i & 2),bool(i & 1))
         for i,name in enumerate(("raw","cap","floor","clamp"))}
FUNCS.update(special3=lambda x: 1 if x == 3 else max(0, x),
             rewrite=lambda x: x if x >= 0 else 0,
             special4=lambda x: 1 if x == 4 else max(0, x))


def current(db, valid, known, subject, relation):
    return [r[0] for r in db.execute('SELECT object FROM ('+ACTIVE+') a' + """
       WHERE a.subject=:s AND a.predicate=:p ORDER BY a.object""",
       dict(v=valid, k=known, s=subject, p=relation))]


def rule(goal, x):
    if goal == "A@1" and x < 0:
        return 0
    if goal in ("B@1", "ADR@1") and x > 1:
        return 1
    if goal == "ADR@2" and x > 1:
        return x
    if goal == "contract@1" and 0 <= x <= 1:
        return x
    return None


def profile(goals):
    answers = []
    for x in DOMAIN:
        constraints = {rule(g, x) for g in goals} - {None}
        answers.append(sorted(constraints))
    return answers


def cover(names, inputs, target=None):
    """Distinguish all distinguishable pairs, leaving equivalences explicit."""
    pairs = list(combinations(names, 2))
    if target is not None:
        pairs = [p for p in pairs if target in p]
    witnesses = {x: {(a,b) for a,b in pairs if FUNCS[a](x) != FUNCS[b](x)} for x in inputs}
    universe = set().union(*witnesses.values())
    for n in range(len(inputs)+1):
        for xs in combinations(inputs, n):
            if set().union(*(witnesses[x] for x in xs)) == universe:
                return dict(questions=xs, unresolved=sorted(set(pairs)-universe))


def classify(db, goals, harness="suite@2", env="desktop"):
    # This toy suite fixes candidate label, function and domain in this file.
    # Never reuse these local names as portable evidence keys.
    expected = profile(goals)
    result = {}
    for name in FUNCS:
        rows = db.execute("""SELECT x,y FROM probe WHERE candidate=? AND harness=?
                              AND env=? AND recorded<=13""", (name,harness,env))
        seen = {x:set() for x in DOMAIN}
        for x,y in rows:
            if x in seen:
                seen[x].add(y)
        if any(len(s)>1 for s in expected):
            verdict = "policy conflict"
        elif any(len(s)>1 for s in seen.values()):
            verdict = "inconsistent observations"
        elif any(s and seen[x] and seen[x] != set(s) for x,s in zip(DOMAIN,expected)):
            verdict = "reject"
        elif any(not s or not seen[x] for x,s in zip(DOMAIN,expected)):
            verdict = "unknown"
        else:
            verdict = "passes bounded contract"
        result[name] = verdict
    return result


def scopes(db, known):
    rows = list(db.execute(ACTIVE + """
       AND a.subject=:subject AND a.object='norm' ORDER BY a.id""",
       dict(v=known, k=known, subject=COPY)))
    confirmed = any(r[2]=="implements" and r[6:8]==("owner","binding") for r in rows)
    disputed = any(r[2]=="disputes" for r in rows)
    return dict(claims=[r[0] for r in rows], families=sorted({r[-1] for r in rows}),
                action="evaluate" if confirmed and not disputed else "ask owner")


def main():
    db = sqlite3.connect(":memory:")
    db.executescript(Path(__file__).with_name("history.sql").read_text())
    out = dict(arrows=list(db.execute("SELECT * FROM arrows")),
               attempts=list(db.execute("SELECT * FROM attempts ORDER BY eid")))
    history = {}
    for v,k in [(6,6),(6,12),(8,8),(8,9),(10,12)]:
        goals = current(db,v,k,"norm","requires")
        history[f"{v}/{k}"] = dict(goals=goals, expected=profile(goals),
                                   note=current(db,v,k,"review@1","note"))
    out["valid/known"] = history
    goals = history["10/12"]["goals"]
    out["approval_cited"] = current(db,6,6,"review@1","cites")
    out["unexplained"] = [s for s in (PUBLIC,COPY) if not current(db,12,12,s,"addresses")]
    out["line_map_remaining"] = sorted(set(current(db,12,12,PUBLIC,"addresses")) & set(goals))
    out["copy"] = {str(t): scopes(db,t) for t in (5,7,12)}
    out["domain"] = DOMAIN
    out["core_cover"] = cover(CORE, DOMAIN)
    out["expanded_cover"] = cover(tuple(FUNCS), DOMAIN)
    out["expanded_plus4"] = cover(tuple(FUNCS), DOMAIN + (4,))
    out["against_floor"] = cover(tuple(FUNCS), DOMAIN, "floor")
    conflicting = history["8/9"]["goals"]
    out["minimal_conflicts"] = []
    for n in range(1, len(conflicting)+1):
        for group in combinations(conflicting,n):
            if (any(len(s)>1 for s in profile(group)) and
                    not any(set(c)<=set(group) for c in out["minimal_conflicts"])):
                out["minimal_conflicts"].append(group)
    out["before"] = classify(db,goals)
    out["probes"] = {}
    out["factors"] = {}
    for lo, hi in ((False,False),(False,True),(True,False),(True,True)):
        name = ("raw","cap","floor","clamp")[2*lo+hi]
        expr = "max(0, x)" if lo else "x"
        expr = f"min(1, {expr})" if hi else expr
        out["factors"][name] = dict(expression=expr, removed=int(not lo)+int(not hi))
    for name,fn in FUNCS.items():
        # These are actual executions of the listed toy functions only.
        ys = [fn(x) for x in DOMAIN]
        out["probes"][name] = ys
        db.executemany("INSERT INTO probe VALUES(?,?,?,?,?,?,?)",
                     [("new-"+name,name,"suite@2","desktop",x,y,13) for x,y in zip(DOMAIN,ys)])
    out["after"] = classify(db,goals)
    out["other_env"] = classify(db,goals,env="other")
    out["conflict"] = classify(db,history["8/9"]["goals"])
    # A counterexample to treating separation as verification.
    minimal = out["expanded_cover"]["questions"]
    mutant = lambda x: 0 if x == 1 else max(0,x)
    out["mutant_agrees_on_questions"] = all(mutant(x)==FUNCS["floor"](x) for x in minimal)
    out["mutant_fails_at"] = [x for x in DOMAIN if mutant(x)!=FUNCS["floor"](x)]
    db.execute("INSERT INTO probe VALUES('retry','floor','suite@2','desktop',2,1,13)")
    out["contradictory_retry"] = classify(db, goals)["floor"]
    # Positive and conflict controls for an authoritative scope binding.
    db.execute("INSERT INTO assertion VALUES('ok',?,'implements','norm',13,13,'owner',"
               "'binding','confirmed scope','scope')",(COPY,))
    out["binding_with_dispute"] = scopes(db,13)
    db.execute("INSERT INTO defeat VALUES('u',14,14,'reader','resolved')")
    out["binding_resolved"] = scopes(db,14)
    # Same software transition, different declarations. Even the multiset
    # of unlabeled links to tickets stays fixed when the goals swap.
    db.execute("""UPDATE assertion SET object=CASE id WHEN 'm1' THEN 'B@1'
                  WHEN 'm2' THEN 'A@1' END WHERE id IN ('m1','m2')""")
    out["swapped"] = dict(arrows=list(db.execute("SELECT * FROM arrows")),
                          attempts=list(db.execute("SELECT * FROM attempts ORDER BY eid")))
    print(json.dumps(out,indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
