#!/usr/bin/env python3
"""How many files differ between HEAD and nearby versions, using tree-only Git operations.

usage: git_distance.py <bare blobless clone> <out.json>
Counts come from `git diff-tree -r --name-only --no-renames A B` (trees only, no blobs fetched).
"""
import json
import statistics
import subprocess
import sys

repo, out = sys.argv[1], sys.argv[2]


def git(*cmd):
    return subprocess.run(["git", "-C", repo, *cmd], check=True, capture_output=True, text=True).stdout


def differ(a, b):
    return sum(1 for line in git("diff-tree", "-r", "--name-only", "--no-renames", a, b).splitlines() if line)


def dist(values):
    values = sorted(values)
    if not values:
        return None
    q = lambda f: values[min(len(values) - 1, int(round(f * (len(values) - 1))))]  # noqa: E731
    return dict(n=len(values), min=values[0], median=statistics.median(values), p90=q(0.9), p99=q(0.99), max=values[-1],
                mean=round(statistics.mean(values), 1))


head = git("rev-parse", "HEAD").strip()
total_files = len(git("ls-tree", "-r", "--name-only", "HEAD").splitlines())
chain = git("rev-list", "--first-parent", "-n", "1001", "HEAD").split()
commits = chain[1:]
counts = [differ(head, c) for c in commits]
# Nearest pre-built tree if one is kept every K first-parent commits (HEAD, HEAD~K, HEAD~2K, ...).
anchored = {}
for k in (10, 100):
    values = []
    for index, c in enumerate(commits, start=1):
        lo, hi = (index // k) * k, (index // k + 1) * k
        cands = [x for x in (lo, hi) if x < len(chain)]
        values.append(min(0 if x == index else differ(chain[x], c) for x in cands))
    anchored[k] = dist(values)
tags = []
for line in git("for-each-ref", "--sort=-creatordate", "--count=30", "--format=%(refname:short) %(creatordate:short)",
                "refs/tags").splitlines():
    name, date = line.split()
    commit = git("rev-parse", f"{name}^{{commit}}").strip()
    tags.append(dict(tag=name, date=date, files_differ=differ(head, commit),
                     commits_between=int(git("rev-list", "--count", f"{commit}..{head}").strip()),
                     commits_ahead=int(git("rev-list", "--count", f"{head}..{commit}").strip())))
at = {str(d): counts[d - 1] for d in (1, 2, 5, 10, 20, 50, 100, 200, 300, 500, 750, 1000) if d <= len(counts)}
buckets = {f"{lo + 1}-{hi}": dist(counts[lo:hi]) for lo, hi in ((0, 10), (10, 100), (100, 500), (500, 1000)) if lo < len(counts)}
within = {str(limit): sum(c <= limit for c in counts) for limit in (10, 50, 100, 500, 1000, 5000)}
result = dict(repo=repo, head=head, head_date=git("log", "-1", "--format=%cs", head).strip(), files_at_head=total_files,
              first_parent=dict(commits=len(counts), oldest_date=git("log", "-1", "--format=%cs", commits[-1]).strip(),
                                distribution=dist(counts), at_distance=at, by_distance_bucket=buckets,
                                commits_within_n_files_of_head=within, counts=counts),
              nearest_prebuilt_every_k_commits=anchored,
              tags=dict(distribution=dist([t["files_differ"] for t in tags]), list=tags))
json.dump(result, open(out, "w"), indent=1)
print(json.dumps({k: v for k, v in result.items() if k != "first_parent"}, indent=1))
fp = dict(result["first_parent"])
fp.pop("counts")
print(json.dumps(fp, indent=1))
