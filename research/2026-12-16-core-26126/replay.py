"""Replay private split recipes into an isolated index. Output only metadata."""
from collections import Counter
import hashlib
import json
import re
import sys
import tempfile

from derive import (BASE, HEAD, LANDED, PARENT, EARLY, MOUNT, OPAQUE, LATE,
                    DIR, sandbox, git, run, plan, files, require)

GRANT = "365d5c7dc7c8f9a6c0ea668438bf995100368a59"
RECIPIENT = "13212ea2ff19afdba45deb83a26186f071c32cda"
FOUNDATION = "f12828edaad2b457cc48db712faf32dc7800f5bc"

def tree(rev):
    return git("rev-parse",rev+"^{tree}")

def patch(a,b,paths):
    if not paths:
        return b""
    require(all(not p.startswith("config/credentials/") for p in paths),"opaque diff")
    return run("diff","--no-renames","--full-index","--no-textconv",
               "--no-ext-diff","--no-color","-U3",a,b,"--",*paths).stdout

def apply(data):
    if data:
        run("apply","--cached","--whitespace=nowarn","-",data=data)

def raw(a,b):
    records={}
    for line in git("diff","--raw","--no-renames","--no-abbrev",a,b).splitlines():
        fields,p=line.split("\t")
        oldmode,newmode,old,new,status=fields.split()
        records[p]=(oldmode[1:],old,newmode,new,status)
    return records

def overlay(entries):
    # Index metadata only. Refuse if a source identity changed.
    rows=git("ls-files","-s","--",*entries).splitlines()
    actual={}
    for row in rows:
        info,p=row.split("\t")
        mode,oid,stage=info.split()
        require(stage=="0","index conflict")
        actual[p]=(mode,oid)
    data=b""
    for p,(om,old,nm,new,s) in entries.items():
        require((om,old)==actual.get(p,("000000","0"*40)),f"stale path {p}")
        data+=f"{nm} {new}\t{p}\n".encode()
    run("update-index","--index-info",data=data)

def history(ps):
    names={p["path"] for p in ps}
    def commits(*args):
        return git("rev-list",*args,BASE+".."+HEAD).splitlines()
    def touched(c):
        return set(files(c+"^",c))
    merges=commits("--first-parent","--merges")
    side={c:int(git("rev-list","--count",c+"^2","--not",c+"^",BASE)) for c in merges}
    require({k:v for k,v in side.items() if v}=={GRANT:17},"side ancestry changed")
    owner={p["path"]:set(p["owners"]) for p in ps}
    counts={}
    for kind,args in [("all",[]),("first_parent",["--first-parent"])]:
        nodes=commits("--no-merges",*args)
        edits=Counter()
        width=Counter()
        unambiguous=0
        for c in nodes:
            paths=touched(c)&names
            edits.update(paths)
            unambiguous+=len({next(iter(owner[p])) for p in paths if len(owner[p])==1})>=2
            width[len(set().union(*(owner[p] for p in paths)))]+=1
        counts[kind]=dict(non_merge=len(nodes),by_review_unit_count=dict(sorted(width.items())),
                          multiple=sum(v for k,v in width.items() if k>1),
                          multiple_excluding_shared=unambiguous,
                          missing_paths=sorted(names-set(edits)),
                          repeated_paths=sum(v>1 for v in edits.values()),touched=len(edits),
                          total_touches=sum(edits.values()))
    require(run("merge-base","--is-ancestor",FOUNDATION,BASE,check=False).returncode==0,"foundation")
    return dict(commits=len(commits()),merges=len(commits("--merges")),first_parent=len(commits("--first-parent")),
                first_parent_merges=len(merges),side_unique=side,
                grant_merge_first_parent_delta=len(touched(GRANT)),
                grant_side_nonmerge=int(git("rev-list","--count","--no-merges",GRANT+"^2","--not",GRANT+"^",BASE)),
                foundation_already_in_base=FOUNDATION,foundation_paths=len(touched(FOUNDATION)),
                foundation_overlap=len(touched(FOUNDATION)&names),
                first_commit_paths=len(touched(commits("--first-parent")[-1])),
                first_commit_overlap=len(touched(commits("--first-parent")[-1])&touched(FOUNDATION)),
                recipient_commit=RECIPIENT,recipient_paths=len(touched(RECIPIENT)),
                label_commits=git("log","--format=%H",BASE+".."+HEAD,"--",ps[5]["path"],ps[6]["path"]).splitlines(),
                commit_path_estimates=counts)

def replay():
    model=plan()
    require(model==json.loads((DIR/"plan.json").read_text()),"stored plan differs")
    ps=model["paths"]
    names=[p["path"] for p in ps]
    units={s["id"]:s for s in model["slices"]}
    all_edits=raw(BASE,HEAD)
    opaque={names[i]:all_edits[names[i]] for i in OPAQUE}
    visible=[p for p in names if p not in opaque]
    delta=files(BASE,PARENT)
    require(run("merge-base","--is-ancestor",BASE,PARENT,check=False).returncode==0,"unexpected ancestry")
    require(files(PARENT,LANDED)==names,"landing changed path set")
    require(set(delta)&set(names)=={names[12]},"expected one upstream overlap")
    model_patch=patch(BASE,HEAD,[names[MOUNT]])
    positions=[m.start() for m in re.finditer(b"^@@ ",model_patch,re.M)]
    require(len(positions)==2,"mount hunk drift")
    header=re.sub(b"^index .*?\n",b"",model_patch[:positions[0]],flags=re.M)
    chunks=[header+model_patch[positions[0]:positions[1]],header+model_patch[positions[1]:]]
    parts={}
    digest={}
    for name,s in units.items():
        selected=set(s["files"])-OPAQUE-{MOUNT}
        a,b=(EARLY,HEAD) if name=="empty" else (BASE,EARLY if name=="ingest" else HEAD)
        data=patch(a,b,[names[i] for i in sorted(selected)])
        if MOUNT in s["files"]:
            data+=chunks[0 if name=="base" else 1]
        require(data.count(b"diff --git ")==len(s["files"])-len(set(s["files"])&OPAQUE),"missing diff")
        parts[name]=data
        digest[name]=hashlib.sha256(data+(repr(sorted(opaque.items())).encode() if name=="deploy" else b"")).hexdigest()
    def reset(rev):
        git("read-tree",rev)
    def index():
        return git("write-tree")
    def one(name):
        apply(parts[name])
        if name=="deploy":
            overlay(opaque)
    def series(start,order,target):
        reset(start)
        prefix={}
        for name in order:
            require(name not in prefix and set(units[name]["needs"])<=prefix.keys(),f"order {name}")
            one(name)
            prefix[name]=index()
        require(prefix.keys()==units.keys() and index()==tree(target),"incomplete replay")
        return prefix
    def reject(data):
        before=index()
        res=run("apply","--cached","--check","-",data=data,check=False)
        require(res.returncode>0 and index()==before and b"error:" in res.stderr,"expected conflict")
        return res.returncode

    alternate="table base account ingest aws workspace writer region empty provider mount share sync connect deploy label".split()
    probes={}
    for start,target in [(BASE,HEAD),(PARENT,LANDED)]:
        first=series(start,list(units),target)
        second=series(start,alternate,target)
        # The simplest equally lossless Git baseline, with no split tracking.
        reset(start)
        apply(patch(BASE,HEAD,visible))
        overlay(opaque)
        baseline=index()
        require(baseline==tree(target),"Git patch baseline")
        # The stronger path baseline can separate the two independent slices.
        reset(start)
        label=[names[i] for i in units["label"]["files"]]
        table=[names[i] for i in units["table"]["files"]]
        apply(patch(BASE,HEAD,table))
        require(index()==second["table"],"table solo")
        apply(patch(BASE,HEAD,label))
        require(index()==first["table"],"commuting pair")
        apply(patch(BASE,HEAD,[p for p in visible if p not in label+table]))
        overlay(opaque)
        git_paths=index()
        require(git_paths==tree(target),"Git path baseline")
        reset(start)
        require(reject(parts["empty"])!=0,"tip needs predecessor")
        one("base")
        one("ingest")
        one("empty")
        ingest=index()
        reset(start)
        one("base")
        apply(patch(BASE,HEAD,[names[i] for i in sorted(set(units["ingest"]["files"])|LATE)]))
        require(index()==ingest,"tip split introduced drift")
        reset(start)
        apply(patch(RECIPIENT+"^",RECIPIENT,label))
        require(index()==first["label"],"label extraction from mixed commit")
        duplicate=reject(parts["label"])
        reset(start)
        one("table")
        require(index()==second["table"],"table solo disagreement")
        # Applying without one disjoint unit must leave exactly the missing pair.
        reset(start)
        for name in alternate[:-1]:
            one(name)
        missing=files(index(),target)
        require(missing==label,"missing-slice detector")
        probes[start]=dict(target=target,expected_tree=tree(target),git_patch=baseline,
                           git_paths=git_paths,canonical=first,alternate=second,
                           omitted_paths=missing,duplicate_rejected_exit=duplicate,tip_alone_rejected=True,
                           base_ingest_empty=ingest)
    # Independent of the selected order, each slice's numstat must reconcile.
    # Check the real per-step counts including both mount-model hunks.
    from derive import stats
    before=BASE
    for name,after in probes[BASE]["canonical"].items():
        s=units[name]
        selected=[names[i] for i in s["files"] if i not in OPAQUE]
        changes=stats(before,after,selected)
        require(set(changes)==set(selected),"step lost paths")
        for key,col in [("add",0),("delete",1)]:
            actual=sum(row[col] for row in changes.values())
            expected=s[key]-len(OPAQUE.intersection(s["files"]))
            require(actual==expected,"step accounting")
        before=after
    # Even though the consumer needs a new keyword, Git accepts only the producer.
    reset(BASE)
    one("provider")
    producer_only=index()
    def binding(rev,i,expr):
        code=git("cat-file","blob",rev+":"+names[i])
        match=re.search(expr,code,re.S)
        require(bool(match),"provider signature drift")
        return "recipient_name:" in match.group(1)
    signature=r"def ensure_table_on_share!\(([^)]*)\)"
    call=r"provider_client.ensure_table_on_share!\((.*?)\n\s*\)"
    pairs={rev:[binding(rev,121,signature),binding(rev,37,call)] for rev in [BASE,producer_only,HEAD]}
    require(list(pairs.values())==[[False,False],[True,False],[True,True]],"contract drift")
    # Contrast blind whole-file assignment with a checked patch on the later base.
    reset(PARENT)
    # Intentionally substitute only the preimage metadata of the overlapped file.
    try:
        overlay(all_edits)
    except ValueError as e:
        require(str(e)==f"stale path {names[12]}" and index()==tree(PARENT),"guard")
    else:
        raise ValueError("should reject stale path")
    moved=all_edits.copy()
    p=names[12]
    moved[p]=raw(PARENT,HEAD)[p]
    overlay(moved)
    stale=index()
    require(files(stale,LANDED)==[p],"expected feature flag discrepancy")
    return dict(history=history(ps),upstream_commits=int(git("rev-list","--count",BASE+".."+PARENT)),
                upstream_paths=len(delta),overlap=[p],stale_overlay_rejected=True,blind_overlay_tree=stale,
                provider_only_tree=producer_only,recipient_keyword_required_supplied=pairs,
                opaque_paths=len(opaque),order=list(units),alternate=alternate,sha256=digest,
                trials=probes)

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        sandbox(sys.argv[1],tmp)
        print(json.dumps(replay(),indent=2))
