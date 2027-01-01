"""Private study of Core 26126. Derive a review plan without writing Core code."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

BASE = "e2c362737e3991e885208ebed7c2bca7bc1f7880"
HEAD = "dcccfb395bcf3fc126175da29c32adb2be03b3f4"
LANDED = "e92efeda49d854dce24424e5269ebaedec6aa628"
PARENT = "1ddeabf60681aade66adb2854392212d4ade55c2"
EARLY = HEAD + "^"
OPAQUE = {116,117}
LATE = {71,112,113,114,161,175}
MOUNT = 10
DIR = Path(__file__).resolve().parent

def run(*args, data=None, check=True):
    return subprocess.run(["git",*args],input=data,stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE,check=check)
def git(*args,data=None):
    return run(*args,data=data).stdout.decode().strip()
def require(condition,message):
    if not condition:
        raise ValueError(message)
def sandbox(objects, tmp):
    objects = Path(objects).resolve(strict=True)
    for k in list(os.environ):
        if k.startswith('GIT_'):
            del os.environ[k]
    os.chdir(tmp)
    os.environ.update(GIT_NO_LAZY_FETCH="1",GIT_OPTIONAL_LOCKS="0",
                      GIT_CONFIG_GLOBAL=os.devnull,GIT_CONFIG_NOSYSTEM="1")
    git("init","--bare","--quiet","--template=", "study.git")
    os.environ.update(GIT_DIR=str(Path(tmp)/"study.git"),
                      GIT_ALTERNATE_OBJECT_DIRECTORIES=str(objects),
                      GIT_INDEX_FILE=str(Path(tmp)/"index"))
    require(git("merge-base","--all",BASE,HEAD)==BASE,"wrong comparison base")
    require(git("rev-parse",LANDED+"^")==PARENT,"wrong landing parent")

# Positions are in the pinned --no-renames path list. One-to-many mappings
# for the mount model and last-commit fix are resolved by replay.py.
def outline():
    slices=[]
    def unit(id,title,needs,warning,*indexes):
        slices.append(dict(id=id,title=title,needs=needs.split(),warning=warning,
                           files=sorted(indexes),add=0,delete=0))
    unit("label","Distinguish setup from an active connection","",
         "Check the active and failed labels in the Vue spec. No new server field.",5,6)
    unit("table","Share the Iceberg table and verify metadata","",
         "Keep the old path deletion with the new class. Check autoloading, pointer races and Glue ownership.",15,23,49,51,148)
    unit("base","Checkpoint regional resources and validate bootstrap settings","",
         "Validation calls the network support predicate. Include it here. Split the mount model before its runtime role methods.",7,10,11,13,14,58,67,68,110,115,118,152,164)
    unit("account","Bind workspaces before isolation","base",
         "Check the shared Unity Catalog helper and existing platform callers.",16,21,36,45,46,122,129)
    unit("ingest","Run managed Iceberg exports on account-scoped input","base",
         "Review the script, writer selection and Temporal replay together. Keep empty replacements adjacent.",8,26,50,52,54,70,71,72,73,111,114,120,160,161,162,163,174,175)
    unit("empty","Clear stale costs on an empty managed export","ingest",
         "Last commit only. It assumes the managed writer and account-scoped workflow. Check old histories.",*LATE)
    unit("aws","Create shared AWS resources and publish the script","ingest",
         "The publisher reads the versioned script. Validate recovery, ownership and replacement of terminated applications.",57,*range(59,66),*range(99,105),106,107,151,*range(153,159))
    unit("workspace","Create shared Databricks resources","account aws",
         "Metadata storage reuses the regional AWS bucket class. Test retry after lost create responses.",28,29,30,38,39,40,78,79,80,85,86,87,134,135,140,141,142)
    unit("region","Coordinate both regional workflows and assertions","workspace",
         "The registry loads both providers. Preserve activity order and verify the second customer reuses ready resources.",17,53,66,69,74,91,97,105,108,109,159)
    unit("writer","Provision the customer table and bounded writer","table ingest",
         "Check destination ownership and isolation between two customers.",55,56,98,149,150)
    unit("provider","Verify catalog, recipient and grant operations","account",
         "Land with share. The required recipient_name argument breaks the old caller. Much test churn is a file split.",48,121,124,125,126,127,128)
    unit("mount","Bind customer identity, runtime role and catalog","writer provider workspace",
         "Second mount-model hunk. Verify recorded roles and mounts on reconnect. Keep the provider and share contract atomic.",10,19,20,22,31,32,33,34,41,43,81,82,83,88,89,131,132,136,137,138,143,145,169,173)
    unit("share","Enforce recipient conflicts and preserve prior grants","mount provider",
         "Required caller update. Check stale jobs, recipient changes and controller redaction before enabling.",4,9,18,24,27,37,47,123,130,139,147)
    unit("sync","Route maintenance and export synchronization","share",
         "Keep existing Temporal histories replayable. Conflict handling spans the activity and enqueue guards.",25,77,84,93,94,95,96,133,167,168,171,172)
    unit("connect","Wire Connect and keep legacy destinations working","sync region empty",
         "Check pinned destinations, race recovery and customer isolation. Keep the flag off pending worker rollout.",12,35,42,44,75,76,90,92,144,146,165,166,170)
    unit("deploy","Assign ownership and stage worker rollout","base",
         "Opaque encrypted files use object IDs only. Review separately with operators. Terraform and worker readiness gate activation.",0,1,2,3,116,117,119)
    return slices

def files(a,b):
    return git("diff","--no-renames","--name-only",a,b).splitlines()
def stats(a,b,paths):
    require(all(not p.startswith('config/credentials/') for p in paths),"opaque path in stats")
    out=git("diff","--no-renames","--no-textconv","--no-ext-diff","--numstat",a,b,"--",*paths)
    return {p:(int(x),int(y)) for x,y,p in (line.split("\t") for line in out.splitlines())}
def plan():
    names=files(BASE,HEAD)
    require(len(names)==176 and {i for i,p in enumerate(names) if p.startswith("config/credentials/")}==OPAQUE,"wrong paths")
    require(set(files(EARLY,HEAD))=={names[i] for i in LATE},"wrong tip")
    status=dict((p,s) for s,p in (row.split("\t") for row in git("diff","--no-renames","--name-status",BASE,HEAD).splitlines()))
    sizes=stats(BASE,HEAD,[p for i,p in enumerate(names) if i not in OPAQUE])
    tip=stats(EARLY,HEAD,[names[i] for i in LATE])
    main=stats(BASE,EARLY,[names[i] for i in LATE])
    slices=outline()
    paths=[]
    for i,p in enumerate(names):
        a,d=(1,1) if i in OPAQUE else sizes[p] # GitHub compare file counts for the encrypted pair
        owners=[s for s in slices if i in s["files"]]
        require(len(owners)==1+(i==MOUNT or i in LATE and p in main),f"ownership {i}")
        for s in owners:
            x,y=a,d
            if i==MOUNT:
                x=2 if s["id"]=="base" else a-2
            elif i in LATE:
                x,y=(tip if s["id"]=="empty" else main)[p]
            s["add"]+=x
            s["delete"]+=y
        paths.append(dict(path=p,status=status[p],add=a,delete=d,
                          test=p.startswith("test/") or "__tests__" in p,owners=[s["id"] for s in owners]))
    require(sum(p["add"] for p in paths)==10668 and sum(p["delete"] for p in paths)==1053,"stat mismatch")
    return dict(base=BASE,head=HEAD,landed=LANDED,parent=PARENT,paths=paths,slices=slices)

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        sandbox(sys.argv[1],tmp)
        print(json.dumps(plan(),indent=2))
