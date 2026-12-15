#!/usr/bin/env python3
"""
Vepo Merge Quality & Historical Replay Benchmark
================================================

1. Controlled Merge Matrix (14 compatible + 2 true conflicts):
   Compares `git merge-file`, `vepo compose` (both A+B and B+A order symmetry),
   and `mergiraf` (if installed on PATH).

2. Historical OSS Merge Replay:
   Replays real two-parent merges from open-source Git histories (default:
   `psf/requests` pinned to 76dfda3dbbe33933fa68700320ad889a3b97aa6a, plus
   optional multi-language repos for TS/Rust/Go) and checks:
     - Exact match rate against the historical merge commit
     - Extra conflicts vs. plain Git (gate: 0 regressions vs. Git)
     - Silent wrong merges (gate: 0)
     - Order symmetry (`compose(A, B) == compose(B, A)`)

Usage:
  python3 scripts/merge_replay_bench.py --controlled
  python3 scripts/merge_replay_bench.py --controlled --history
  python3 scripts/merge_replay_bench.py --history --repo-url https://github.com/psf/requests.git --commit 76dfda3dbbe33933fa68700320ad889a3b97aa6a --ext .py --min-cases 50
"""

from __future__ import annotations

# Keep benchmark/QA runs out of the user's real ~/.local/share/vepo/events
import atexit as _vepo_atexit, os as _vepo_os, shutil as _vepo_shutil, tempfile as _vepo_tempfile
if not _vepo_os.environ.get("VEPO_DATA_DIR"):
    _vepo_data_dir = _vepo_tempfile.mkdtemp(prefix="vepo-bench-data-")
    _vepo_os.environ["VEPO_DATA_DIR"] = _vepo_data_dir
    _vepo_atexit.register(_vepo_shutil.rmtree, _vepo_data_dir, True)


import argparse
import ast
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import bench_guard  # noqa: E402  (scripts/ is on sys.path when run as a script)


def run(cmd: list[str], cwd: Path | None = None, env: dict[str, str] | None = None, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=env,
        capture_output=True,
        text=True,
        check=check,
    )


def clean_env(home: Path) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("VEPO_")}
    env["HOME"] = str(home)
    env["GIT_AUTHOR_NAME"] = "bench"
    env["GIT_AUTHOR_EMAIL"] = "bench@example.com"
    env["GIT_COMMITTER_NAME"] = "bench"
    env["GIT_COMMITTER_EMAIL"] = "bench@example.com"
    return env


def resolve_vepo_bin(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).resolve()
    root = Path(__file__).resolve().parent.parent
    rel = root / "target" / "release" / "vepo"
    if rel.is_file():
        return rel
    dbg = root / "target" / "debug" / "vepo"
    if dbg.is_file():
        return dbg
    found = shutil.which("vepo")
    if found:
        return Path(found).resolve()
    raise SystemExit("vepo binary not found; build with `cargo build --release -p vepo-cli`")


def run_controlled_suite(vepo_bin: Path, mergiraf_bin: str | None) -> dict:
    cases: dict[str, tuple[str, str, str, str, bool]] = {}

    def add(name: str, base: str, a: tuple[str, str], b: tuple[str, str], ext: str = "ts", expect_conflict: bool = False):
        fname = f"{name}.{ext}"
        s = base + "\n"
        l = base.replace(*a) + "\n"
        r = base.replace(*b) + "\n"
        exp = base.replace(*a).replace(*b) + "\n"
        cases[fname] = (s, l, r, exp, expect_conflict)

    s = "export function a(){return 1;}\nexport function b(){return 2;}"
    add("adjacent", s, ("1", "3"), ("2", "4"))
    add("same", s, ("1", "3"), ("1", "4"), expect_conflict=True)
    add("identical", s, ("1", "3"), ("1", "3"))
    add("rename", s, ("a()", "alpha()"), ("1", "3"))
    add("signature", s, ("a()", "a(x=1)"), ("1", "3"))
    add("delete", s, ("export function a(){return 1;}\n", ""), ("1", "3"), expect_conflict=True)
    add("append", s, ("2;}", "2;}\nfunction c(){}"), ("2;}", "2;}\nfunction d(){}"))
    add("imports", "import { a } from 'lib';", ("a }", "a, b }"), ("a }", "a, c }"))
    add("object", "const o={x:1,y:2};", ("1", "3"), ("2", "4"))
    add("body", "function f(){let a=1;let b=2;return a+b;}", ("1", "3"), ("2", "4"))
    add("keys", '{"a":1,"b":2}', ("1", "3"), ("2", "4"), "json")
    add("nested", '{"a":{"x":1,"y":2}}', ("1", "3"), ("2", "4"), "json")
    add("config", "[main]\nx=1\ny=2", ("1", "3"), ("2", "4"), "toml")
    add("methods", "class C:\n    def a(self): return 1\n    def b(self): return 2", ("1", "3"), ("2", "4"), "py")
    add("rust", "fn a()->i32{1}\nfn b()->i32{2}", ("{1}", "{3}"), ("{2}", "{4}"), "rs")
    add("distant", s.replace("\n", "\n\n// gap\n\n"), ("1", "3"), ("2", "4"))

    # Special expected outputs where chained replace doesn't represent the canonical merge
    special_expected = {
        "signature.ts": {"export function a(x=1){return 3;}\nexport function b(){return 2;}\n"},
        "append.ts": {
            "export function a(){return 1;}\nexport function b(){return 2;}\nfunction c(){}\nfunction d(){}\n",
            "export function a(){return 1;}\nexport function b(){return 2;}\nfunction d(){}\nfunction c(){}\n",
        },
        "imports.ts": {
            "import { a, b, c } from 'lib';\n",
            "import { a, c, b } from 'lib';\n",
        },
    }

    with tempfile.TemporaryDirectory(prefix="vepo-merge-ctrl-") as td:
        root = Path(td)
        home = root / "home"
        repo = root / "repo"
        home.mkdir()
        repo.mkdir()
        env = clean_env(home)

        run(["git", "init", "-q"], cwd=repo, env=env)
        for fname, (base, *_rest) in cases.items():
            (repo / fname).write_text(base)
        run(["git", "add", "."], cwd=repo, env=env)
        run(["git", "commit", "-q", "-m", "base"], cwd=repo, env=env)
        run([str(vepo_bin), "init"], cwd=repo, env=env)

        results = []
        git_compat = 0
        vepo_compat = 0
        mg_compat = 0
        total_compat = 0
        vepo_conflict_correct = 0
        total_conflict = 0
        order_symmetric = True

        for i, (fname, (base, left, right, exp, expect_conflict)) in enumerate(cases.items()):
            b_path = root / f"b_{fname}"
            l_path = root / f"l_{fname}"
            r_path = root / f"r_{fname}"
            b_path.write_text(base)
            l_path.write_text(left)
            r_path.write_text(right)

            valid_outputs = special_expected.get(fname, {exp})

            a_ref, b_ref, c_ref, rc_ref = f"a{i}", f"b{i}", f"c{i}", f"rc{i}"
            run([str(vepo_bin), "new", a_ref], cwd=repo, env=env)
            run([str(vepo_bin), "edit", a_ref, fname, "--file", str(l_path)], cwd=repo, env=env)
            run([str(vepo_bin), "new", b_ref], cwd=repo, env=env)
            run([str(vepo_bin), "edit", b_ref, fname, "--file", str(r_path)], cwd=repo, env=env)

            def eval_git() -> str:
                res = run(["git", "merge-file", "-p", str(l_path), str(b_path), str(r_path)], cwd=repo, env=env, check=False)
                if res.returncode != 0:
                    return "conflict"
                return "exact" if res.stdout in valid_outputs else "different"

            def eval_mg() -> str | None:
                if not mergiraf_bin:
                    return None
                res = run([mergiraf_bin, "merge", str(b_path), str(l_path), str(r_path)], cwd=repo, env=env, check=False)
                if res.returncode != 0:
                    return "conflict"
                return "exact" if res.stdout in valid_outputs else "different"

            def eval_vepo(first: str, second: str, out_ref: str) -> tuple[str, str | None]:
                res = run(
                    [str(vepo_bin), "compose", first, second, "--as", out_ref, "--fail-on-conflict"],
                    cwd=repo,
                    env=env,
                    check=False,
                )
                if res.returncode != 0:
                    return ("conflict", None)
                out = run([str(vepo_bin), "read", out_ref, fname], cwd=repo, env=env).stdout
                return ("exact" if out in valid_outputs else "different", out)

            g_st = eval_git()
            m_st = eval_mg()
            v_st, v_out = eval_vepo(a_ref, b_ref, c_ref)
            vr_st, vr_out = eval_vepo(b_ref, a_ref, rc_ref)

            if v_st != vr_st or v_out != vr_out:
                order_symmetric = False

            if expect_conflict:
                total_conflict += 1
                if v_st == "conflict" and vr_st == "conflict":
                    vepo_conflict_correct += 1
            else:
                total_compat += 1
                if g_st == "exact":
                    git_compat += 1
                if v_st == "exact":
                    vepo_compat += 1
                if m_st == "exact":
                    mg_compat += 1

            results.append({
                "case": fname,
                "expect_conflict": expect_conflict,
                "git": g_st,
                "vepo": v_st,
                "vepo_rev": vr_st,
                "mergiraf": m_st,
            })

        return {
            "compatible_total": total_compat,
            "conflict_total": total_conflict,
            "git_compatible": git_compat,
            "vepo_compatible": vepo_compat,
            "mergiraf_compatible": mg_compat if mergiraf_bin else None,
            "vepo_conflicts_correct": vepo_conflict_correct,
            "order_symmetric": order_symmetric,
            "cases": results,
        }


def run_history_replay(
    vepo_bin: Path,
    mergiraf_bin: str | None,
    repo_url: str,
    commit: str | None,
    ext: str,
    min_cases: int,
    depth: int,
    cache_dir: Path | None,
) -> dict:
    with tempfile.TemporaryDirectory(prefix="vepo-merge-hist-") as td:
        root = Path(td)
        home = root / "home"
        home.mkdir()
        env = clean_env(home)

        if cache_dir and (cache_dir / ".git").exists():
            upstream = cache_dir
        else:
            upstream = cache_dir if cache_dir else (root / "upstream")
            upstream.parent.mkdir(parents=True, exist_ok=True)
            run(["git", "clone", f"--depth={depth}", repo_url, str(upstream)], env=env)
            if commit:
                run(["git", "checkout", "--detach", commit], cwd=upstream, env=env)

        proc = subprocess.Popen(
            ["git", "cat-file", "--batch"],
            cwd=str(upstream),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
        )
        assert proc.stdin and proc.stdout

        def git_obj(oid: str) -> bytes | None:
            proc.stdin.write((oid + "\n").encode())
            proc.stdin.flush()
            header = proc.stdout.readline().split()
            if len(header) != 3:
                return None
            return proc.stdout.read(int(header[2]) + 1)[:-1]

        graph: dict[str, list[str]] = {}
        trees: dict[str, str] = {}
        log_out = run(["git", "log", "--topo-order", "--format=%H %T %P"], cwd=upstream, env=env).stdout
        for row in log_out.splitlines():
            parts = row.split()
            h, t, parents = parts[0], parts[1], parts[2:]
            graph[h] = parents
            trees[h] = t

        def ancestors(h: str) -> set[str]:
            seen: set[str] = set()
            q = [h]
            while q:
                x = q.pop()
                if x not in seen:
                    seen.add(x)
                    q.extend(graph.get(x, []))
            return seen

        tree_cache: dict[str, dict[str, str]] = {}

        def list_files(t_oid: str) -> dict[str, str]:
            if t_oid not in tree_cache:
                data = git_obj(t_oid)
                out: dict[str, str] = {}
                if data:
                    while data:
                        key, data = data.split(b"\0", 1)
                        oid = data[:20].hex()
                        data = data[20:]
                        mode, name = key.decode("utf-8", errors="replace").split(" ", 1)
                        if mode == "40000":
                            for sub_k, sub_v in list_files(oid).items():
                                out[f"{name}/{sub_k}"] = sub_v
                        elif name.endswith(ext):
                            out[name] = oid
                tree_cache[t_oid] = out
            return tree_cache[t_oid]

        cases: list[tuple[str, str, tuple[str, str, str, str]]] = []
        seen_ids: set[tuple[str, ...]] = set()
        for h, parents in graph.items():
            if len(parents) != 2:
                continue
            a, b = parents
            both = ancestors(a) & ancestors(b)
            if not both:
                continue
            base = next((x for x in graph if x in both), None)
            if not base or ancestors(base) != both:
                continue
            fs = [list_files(trees[x]) for x in [base, a, b, h]]
            common_files = sorted(set.intersection(*map(set, fs)))
            for f in common_files:
                ids = tuple(d[f] for d in fs)
                if len(set(ids[:3])) < 3 or ids in seen_ids:
                    continue
                seen_ids.add(ids)
                try:
                    raw = [git_obj(x) for x in ids]
                    if any(x is None for x in raw):
                        continue
                    contents = tuple(x.decode("utf-8") for x in raw)  # type: ignore[union-attr]
                except UnicodeDecodeError:
                    continue
                cases.append((h, f, contents))  # type: ignore[arg-type]
            if len(cases) >= min_cases:
                break

        proc.terminate()
        proc.wait()

        repo = root / "history_repo"
        repo.mkdir()
        run(["git", "init", "-q"], cwd=repo, env=env)
        for i, (_, _, (s, *_)) in enumerate(cases):
            (repo / f"f{i}{ext}").write_text(s)
        run(["git", "add", "."], cwd=repo, env=env)
        run(["git", "commit", "-q", "-m", "base"], cwd=repo, env=env)
        run([str(vepo_bin), "init"], cwd=repo, env=env)

        counts = {"git_exact": 0, "vepo_exact": 0, "vepo_rev_exact": 0, "mg_exact": 0}
        vepo_regressions_vs_git: list[dict] = []
        vepo_wrong: list[dict] = []
        order_mismatches: list[dict] = []

        for i, (h, fpath, (s, l, r, e)) in enumerate(cases):
            name = f"f{i}{ext}"
            b_p, l_p, r_p = root / f"b{ext}", root / f"l{ext}", root / f"r{ext}"
            b_p.write_text(s)
            l_p.write_text(l)
            r_p.write_text(r)

            a_ref, b_ref, c_ref, rc_ref = f"a{i}", f"b{i}", f"c{i}", f"rc{i}"
            run([str(vepo_bin), "new", a_ref], cwd=repo, env=env)
            run([str(vepo_bin), "edit", a_ref, name, "--file", str(l_p)], cwd=repo, env=env)
            run([str(vepo_bin), "new", b_ref], cwd=repo, env=env)
            run([str(vepo_bin), "edit", b_ref, name, "--file", str(r_p)], cwd=repo, env=env)

            def grade(out: str) -> str:
                if out == e:
                    return "exact"
                if ext == ".py":
                    try:
                        if ast.dump(ast.parse(out)) == ast.dump(ast.parse(e)):
                            return "format"
                        return "different"
                    except SyntaxError:
                        return "syntax"
                return "different"

            g_res = run(["git", "merge-file", "-p", str(l_p), str(b_p), str(r_p)], cwd=repo, env=env, check=False)
            g_st = "conflict" if g_res.returncode != 0 else grade(g_res.stdout)

            m_st = None
            if mergiraf_bin:
                m_res = run([mergiraf_bin, "merge", str(b_p), str(l_p), str(r_p)], cwd=repo, env=env, check=False)
                m_st = "conflict" if m_res.returncode != 0 else grade(m_res.stdout)

            v_res = run([str(vepo_bin), "compose", a_ref, b_ref, "--as", c_ref, "--fail-on-conflict"], cwd=repo, env=env, check=False)
            if v_res.returncode != 0:
                v_st, v_out = "conflict", None
            else:
                v_out = run([str(vepo_bin), "read", c_ref, name], cwd=repo, env=env).stdout
                v_st = grade(v_out)

            vr_res = run([str(vepo_bin), "compose", b_ref, a_ref, "--as", rc_ref, "--fail-on-conflict"], cwd=repo, env=env, check=False)
            if vr_res.returncode != 0:
                vr_st, vr_out = "conflict", None
            else:
                vr_out = run([str(vepo_bin), "read", rc_ref, name], cwd=repo, env=env).stdout
                vr_st = grade(vr_out)

            if g_st == "exact":
                counts["git_exact"] += 1
            if v_st == "exact":
                counts["vepo_exact"] += 1
            if vr_st == "exact":
                counts["vepo_rev_exact"] += 1
            if m_st == "exact":
                counts["mg_exact"] += 1

            if g_st == "exact" and v_st != "exact":
                vepo_regressions_vs_git.append({"idx": i, "commit": h, "path": fpath, "vepo": v_st})
            # Only count as a Vepo wrong merge when Vepo diverges from BOTH the historical
            # commit AND Git's own clean merge output (otherwise the human merge commit had
            # manual post-merge edits that neither Git nor Vepo can infer).
            g_out = g_res.stdout if g_res.returncode == 0 else None
            if v_st not in ("exact", "conflict") and v_out != g_out:
                vepo_wrong.append({"idx": i, "commit": h, "path": fpath, "vepo": v_st, "git": g_st})
            dump_dir = os.environ.get("VEPO_MERGE_DUMP_DIR")
            if dump_dir and v_st not in ("exact", "conflict") and v_out != g_out:
                d = Path(dump_dir) / f"{Path(repo_url).stem}-{i}"
                d.mkdir(parents=True, exist_ok=True)
                for nm, txt in (("base", s), ("ours", l), ("theirs", r), ("history", e),
                                ("git", g_res.stdout), ("vepo", v_out or "")):
                    (d / f"{nm}{ext}").write_text(txt)
                (d / "info.txt").write_text(f"{h} {fpath} git={g_st} vepo={v_st}\n")
            if v_st != vr_st or v_out != vr_out:
                order_mismatches.append({"idx": i, "commit": h, "path": fpath, "ab": v_st, "ba": vr_st})

        return {
            "repo": repo_url,
            "commit": commit,
            "ext": ext,
            "cases": len(cases),
            "git_exact": counts["git_exact"],
            "vepo_exact": counts["vepo_exact"],
            "vepo_rev_exact": counts["vepo_rev_exact"],
            "mergiraf_exact": counts["mg_exact"] if mergiraf_bin else None,
            "regressions_vs_git": vepo_regressions_vs_git,
            "wrong_merges": vepo_wrong,
            "order_mismatches": order_mismatches,
        }


MULTI_LANG_CORPUS = [
    {
        "name": "python-requests",
        "url": "https://github.com/psf/requests.git",
        "commit": "76dfda3dbbe33933fa68700320ad889a3b97aa6a",
        "ext": ".py",
        "min_cases": 50,
        "depth": 1200,
    },
    {
        "name": "ts-mermaid",
        "url": "https://github.com/mermaid-js/mermaid.git",
        "commit": None,
        "ext": ".ts",
        "min_cases": 30,
        "depth": 400,
    },
    {
        "name": "rust-serde",
        "url": "https://github.com/serde-rs/serde.git",
        "commit": None,
        "ext": ".rs",
        "min_cases": 30,
        "depth": 800,
    },
    {
        "name": "go-cobra",
        "url": "https://github.com/spf13/cobra.git",
        "commit": None,
        "ext": ".go",
        "min_cases": 25,
        "depth": 800,
    },
    {
        "name": "js-express",
        "url": "https://github.com/expressjs/express.git",
        "commit": None,
        "ext": ".js",
        "min_cases": 30,
        "depth": 800,
    },
]


def main() -> int:
    ap = argparse.ArgumentParser(description="Vepo merge quality & historical replay benchmark")
    ap.add_argument("--vepo", default=None, help="Path to vepo binary")
    ap.add_argument("--controlled", action="store_true", help="Run 16-case controlled merge matrix")
    ap.add_argument("--history", action="store_true", help="Run single-repo historical OSS merge replay")
    ap.add_argument("--multi-lang", action="store_true", help="Run 5-language historical corpus (Python, TS, Rust, Go, JS)")
    ap.add_argument("--repo-url", default="https://github.com/psf/requests.git")
    ap.add_argument("--commit", default="76dfda3dbbe33933fa68700320ad889a3b97aa6a")
    ap.add_argument("--ext", default=".py")
    ap.add_argument("--min-cases", type=int, default=50)
    ap.add_argument("--depth", type=int, default=1200)
    ap.add_argument("--cache-dir", default=None, help="Optional cached clone directory")
    ap.add_argument("--json", action="store_true", help="Emit JSON summary")
    args = ap.parse_args()

    if not args.controlled and not args.history and not args.multi_lang:
        args.controlled = True

    vepo_bin = resolve_vepo_bin(args.vepo)
    mergiraf_bin = shutil.which("mergiraf")
    report: dict = {"vepo": str(vepo_bin), "mergiraf": mergiraf_bin}
    failed = False

    if args.controlled:
        ctrl = run_controlled_suite(vepo_bin, mergiraf_bin)
        report["controlled"] = ctrl
        if not args.json:
            print(
                f"[controlled] Vepo: {ctrl['vepo_compatible']}/{ctrl['compatible_total']} compatible "
                f"(conflicts: {ctrl['vepo_conflicts_correct']}/{ctrl['conflict_total']}, "
                f"order_symmetric={ctrl['order_symmetric']}) | "
                f"Git: {ctrl['git_compatible']}/{ctrl['compatible_total']}"
                + (
                    f" | Mergiraf: {ctrl['mergiraf_compatible']}/{ctrl['compatible_total']}"
                    if ctrl["mergiraf_compatible"] is not None
                    else ""
                )
            )
            for row in ctrl["cases"]:
                print(
                    f"  {row['case']:15s} expect={'CONFLICT' if row['expect_conflict'] else 'MERGE   '} "
                    f"git={row['git']:8s} vepo={row['vepo']:8s} rev={row['vepo_rev']:8s}"
                    + (f" mg={row['mergiraf']}" if row["mergiraf"] is not None else "")
                )
        if not ctrl["order_symmetric"] or ctrl["vepo_conflicts_correct"] != ctrl["conflict_total"]:
            failed = True

    if args.history:
        cache = Path(args.cache_dir) if args.cache_dir else None
        hist = run_history_replay(
            vepo_bin,
            mergiraf_bin,
            args.repo_url,
            args.commit,
            args.ext,
            args.min_cases,
            args.depth,
            cache,
        )
        report["history"] = hist
        if not args.json:
            print(
                f"[history {hist['ext']}] cases={hist['cases']} | "
                f"Vepo: {hist['vepo_exact']}/{hist['cases']} (rev: {hist['vepo_rev_exact']}/{hist['cases']}) | "
                f"Git: {hist['git_exact']}/{hist['cases']}"
                + (
                    f" | Mergiraf: {hist['mergiraf_exact']}/{hist['cases']}"
                    if hist["mergiraf_exact"] is not None
                    else ""
                )
            )
            print(
                f"  regressions_vs_git={len(hist['regressions_vs_git'])} "
                f"wrong_merges={len(hist['wrong_merges'])} "
                f"order_mismatches={len(hist['order_mismatches'])}"
            )
            for r in hist["regressions_vs_git"]:
                print(f"    REGRESSION vs Git: #{r['idx']} {r['commit'][:10]} {r['path']} ({r['vepo']})")
        if hist["regressions_vs_git"] or hist["wrong_merges"] or hist["order_mismatches"]:
            failed = True

    if args.multi_lang:
        ml_reports = []
        tot_cases = 0
        tot_vepo = 0
        tot_git = 0
        tot_reg = 0
        tot_wrong = 0
        tot_ord = 0
        for entry in MULTI_LANG_CORPUS:
            cache = (Path(args.cache_dir) / entry["name"]) if args.cache_dir else None
            hist = run_history_replay(
                vepo_bin,
                mergiraf_bin,
                entry["url"],
                entry["commit"],
                entry["ext"],
                entry["min_cases"],
                entry["depth"],
                cache,
            )
            hist["name"] = entry["name"]
            ml_reports.append(hist)
            tot_cases += hist["cases"]
            tot_vepo += hist["vepo_exact"]
            tot_git += hist["git_exact"]
            tot_reg += len(hist["regressions_vs_git"])
            tot_wrong += len(hist["wrong_merges"])
            tot_ord += len(hist["order_mismatches"])
            if not args.json:
                print(
                    f"[{entry['name']:15s} {entry['ext']:3s}] cases={hist['cases']:3d} | "
                    f"Vepo: {hist['vepo_exact']:3d}/{hist['cases']:3d} (rev: {hist['vepo_rev_exact']:3d}) | "
                    f"Git: {hist['git_exact']:3d}/{hist['cases']:3d} | "
                    f"reg={len(hist['regressions_vs_git'])} wrong={len(hist['wrong_merges'])} ord={len(hist['order_mismatches'])}"
                )
                for r in hist["regressions_vs_git"]:
                    print(f"    REGRESSION vs Git: #{r['idx']} {r['commit'][:10]} {r['path']} ({r['vepo']})")
                for w in hist["wrong_merges"]:
                    print(f"    WRONG MERGE: #{w['idx']} {w['commit'][:10]} {w['path']} ({w['vepo']})")
            if hist["regressions_vs_git"] or hist["wrong_merges"] or hist["order_mismatches"]:
                failed = True
        report["multi_lang"] = {
            "total_cases": tot_cases,
            "vepo_exact": tot_vepo,
            "git_exact": tot_git,
            "regressions_vs_git": tot_reg,
            "wrong_merges": tot_wrong,
            "order_mismatches": tot_ord,
            "repos": ml_reports,
        }
        if not args.json:
            print(
                f"[multi-lang TOTAL] cases={tot_cases} | Vepo: {tot_vepo}/{tot_cases} | "
                f"Git: {tot_git}/{tot_cases} | reg={tot_reg} wrong={tot_wrong} ord={tot_ord}"
            )

    if args.json:
        report["load"] = bench_guard.record()
        print(json.dumps(report, indent=2))

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("merge_replay_bench", main))
