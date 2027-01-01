#!/usr/bin/env python3
"""Differential test of `vepo grep` against ripgrep on a synthetic repository and on ripgrep's source.

For every pattern, the set of matching files (and of matching path:line pairs) from
`vepo grep <delta> <pattern> --max 10000000` is compared with `rg` run over exactly the tracked
files. Each pattern is run twice with vepo: before any search index exists ("cold") and after the
background index build has finished ("warm"). Nothing is hidden: every disagreement is printed.
"""
import argparse
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import time

MAXM = "10000000"
LINE = re.compile(r"^(?:\[Δ\]|   ) (.+?):(\d+): ?(.*)$")


def sh(cwd, *cmd, env=None, check=True):
    p = subprocess.run([str(c) for c in cmd], cwd=cwd, env=env, capture_output=True)
    if check and p.returncode:
        raise RuntimeError(f"{' '.join(map(str, cmd))} rc={p.returncode}\n{p.stderr.decode(errors='replace')[-1500:]}")
    return p


def make_synthetic(root):
    """A few hundred text files whose vocabulary has no 'a' and no 't', plus planted cases."""
    rnd = random.Random(20261215)
    cons, vow = "bdfgklmnprsvz", "eiou"
    vocab = sorted({"".join(rnd.choice(cons) + rnd.choice(vow) for _ in range(rnd.randint(2, 4))) for _ in range(500)})

    def line():
        return " ".join(rnd.choice(vocab) for _ in range(rnd.randint(3, 12)))

    def body(n):
        return "\n".join(line() for _ in range(n)) + "\n"
    root.mkdir(parents=True)
    count = 0
    for d in range(16):
        for f in range(20):
            path = root / f"src/mod_{d:02d}/file_{f:02d}.{rnd.choice(['rs', 'py', 'txt', 'md'])}"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body(rnd.randint(20, 200)))
            count += 1
    planted = {}

    def plant(rel, text, note, mode="w"):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if mode == "wb":
            path.write_bytes(text)
        else:
            path.write_text(text, newline="")
        planted[rel] = note

    # Old report 1: `[abc]at` missed a file containing `cat` (repository above 200 files).
    plant("cases/only_cat.txt", body(30) + "the cat line\n" + body(30), "only file containing 'cat'")
    plant("cases/only_bat.txt", body(10) + "bat\n", "only file containing 'bat'")
    plant("cases/xat.txt", body(10) + "xat zat\n", "must not match [abc]at")
    # Old report 2: a literal search missed a unique token inside a 2.25 MB text file.

    def big(rel, size, token, where):
        chunks, total = [], 0
        while total < size:
            text = line() + "\n"
            chunks.append(text)
            total += len(text)
        index = {"start": 0, "middle": len(chunks) // 2, "end": len(chunks)}[where]
        chunks.insert(index, f"prefix {token} suffix\n")
        plant(rel, "".join(chunks), f"{size / 1e6:.2f} MB, unique token {token} at the {where}")
    big("big/large_2_25mb.txt", 2_250_000, "UNIQTOKEN_225_q7x", "middle")
    big("big/large_1mb.txt", 1_000_000, "UNIQTOKEN_1MB_w3k", "end")
    big("big/large_2_05mb.txt", 2_050_000, "UNIQTOKEN_205_j8v", "start")
    big("big/large_3mb.txt", 3_000_000, "UNIQTOKEN_3MB_h2c", "end")
    big("big/large_5mb.txt", 5_000_000, "UNIQTOKEN_5MB_y9d", "middle")
    big("big/large_17mb.txt", 17_000_000, "UNIQTOKEN_17MB_e4n", "middle")
    plant("cases/long_line.txt", body(5) + "x" * 3000 + " LONGLINETOKEN_r5 " + "y" * 3000 + "\n" + body(5),
          "token inside a 6,000 character line")
    plant("cases/minified.js", "var q=1;" * 2000 + "MINIFIEDTOKEN_k1;" + "var z=2;" * 2000 + "\n", "one 32 KB line")
    plant("cases/crlf.txt", "first line\r\nCRLFTOKEN_m4 here\r\nlast_END\r\n", "CRLF line endings")
    plant("cases/unicode.txt", "naïve café\n日本語のテキスト\nΑλφα βήτα\nplain ascii\n", "non-ASCII text")
    plant("cases/case.txt", "Hello World\nhello world\nHELLO WORLD\n", "case variants")
    plant("cases/meta.txt", "value a.b here\ncall foo(bar) now\nsum x+y done\npath C:\\dir\\file\nprice $5.00\n"
          "star a*b\nbracket [idx]\nbrace {k}\npipe p|q\ncaret ^top\n", "regex metacharacters as literals")
    plant("cases/anchors.txt", "START_alpha middle\nmiddle START_beta\nsome line_END\n_END not at end x\n\n\nindent   \n",
          "anchors and empty lines")
    plant("cases/no_newline.txt", body(3) + "NONEWLINETOKEN_p0", "no trailing newline")
    plant("cases/empty.txt", "", "empty file")
    plant("cases/digits.txt", "id 12345\nid 7\nversion 1.2.3\nhex 0xDEADbeef\ndate 2026-12-15\n", "digits")
    plant("cases/repeat.txt", "aaa\naaaa\nab\nabab\nabcabc\nfoo  bar\nfoo\tbar\n", "repetition")
    plant(".hidden/secret.txt", "HIDDENTOKEN_z2\n", "tracked file in a dot directory")
    plant("cases/with space.txt", "SPACETOKEN_c6\n", "path with a space")
    plant("cases/binary.dat", b"BINTOKEN_u1 text before\0after BINTOKEN_u1\n", "contains a NUL byte", mode="wb")
    plant("cases/words.txt", "catalog concat cat bobcat\nword-boundary cat.\nscatter\n", "word boundaries around cat")
    return count + len(planted), planted


PATTERNS = [
    # (pattern, note)
    ("[abc]at", "old report 1: character class"),
    ("cat", "literal"),
    ("bat", "literal"),
    ("UNIQTOKEN_225_q7x", "old report 2: unique token in the 2.25 MB file"),
    ("UNIQTOKEN_1MB_w3k", "token only in a 1 MB file"),
    ("UNIQTOKEN_205_j8v", "token only in a 2.05 MB file"),
    ("UNIQTOKEN_3MB_h2c", "token only in a 3 MB file"),
    ("UNIQTOKEN_5MB_y9d", "token only in a 5 MB file"),
    ("UNIQTOKEN_17MB_e4n", "token only in a 17 MB file"),
    ("UNIQTOKEN_[0-9A-Z]+_[a-z0-9]+", "regex across all large files"),
    ("UNIQTOKEN_(225|5MB)_", "alternation over large-file tokens"),
    ("LONGLINETOKEN_r5", "token in a long line"),
    ("MINIFIEDTOKEN_k1", "token in a minified line"),
    ("CRLFTOKEN_m4", "CRLF file"),
    ("_END$", "end anchor (CRLF and LF)"),
    ("^START_", "start anchor"),
    ("^START_[a-z]+ middle$", "both anchors"),
    ("^$", "empty lines"),
    ("NONEWLINETOKEN_p0", "last line without newline"),
    ("HIDDENTOKEN_z2", "dot directory"),
    ("SPACETOKEN_c6", "path with a space"),
    ("BINTOKEN_u1", "binary file"),
    ("hello", "case sensitive literal"),
    ("Hello", "case sensitive literal"),
    ("(?i)hello", "inline case-insensitive flag"),
    ("[Hh]ello [Ww]orld", "classes"),
    ("HELLO|naïve", "alternation with non-ASCII"),
    ("café", "non-ASCII literal"),
    ("日本語", "CJK literal"),
    ("βήτα", "Greek literal"),
    (r"a\.b", "escaped dot"),
    ("a.b", "dot wildcard"),
    (r"foo\(bar\)", "escaped parens"),
    (r"x\+y", "escaped plus"),
    (r"\$5\.00", "escaped dollar"),
    (r"\[idx\]", "escaped brackets"),
    (r"p\|q", "escaped pipe"),
    (r"\bcat\b", "word boundary"),
    (r"cat\w+", "word class"),
    (r"\d{5}", "counted repetition"),
    (r"\d+\.\d+\.\d+", "version number"),
    ("0x[0-9a-fA-F]+", "hex class"),
    ("a{4}", "counted literal"),
    ("(ab){2}", "group repetition"),
    (r"foo\s+bar", "whitespace class"),
    ("[^a-z ]at", "negated class"),
    ("b[aeiou]t|c[aeiou]t", "alternation of classes"),
    ("(cat|bat)$", "alternation with anchor"),
    ("NOSUCHTOKEN_anywhere_0", "no match"),
    ("fn main", "code literal"),
    (r"fn [a-z_]+\(", "function definitions"),
    ("impl .* for ", "impl blocks"),
    ("[A-Z][a-z]+Error", "error type names"),
    ("TODO|FIXME", "alternation"),
    ("^use std::", "anchored import"),
    (r"#\[derive\(.*Debug.*\)\]", "derive attribute"),
    ("unsafe", "literal"),
    ("ripgrep requires at least one pattern", "unique sentence"),
    (r"\bglobset\b", "word boundary in code"),
    ("[xyz]{3}", "class repetition"),
    (r"^\s*//!", "doc comments"),
    ("License", "literal in docs"),
]


def is_binary(path):
    try:
        with open(path, "rb") as handle:
            return b"\0" in handle.read()
    except OSError:
        return False


def run_repo(name, repo, vepo, env, out):
    files = [x for x in sh(repo, "git", "ls-files", "-z", env=env).stdout.decode().split("\0") if x]
    sh(repo, vepo, "init", env=env)
    sh(repo, vepo, "new", "chk", env=env)
    index_dir = Path(env["VEPO_INDEX_DIR"])

    def index_files():
        return sorted((str(p.relative_to(index_dir)), p.stat().st_size) for p in index_dir.rglob("*") if p.is_file()) \
            if index_dir.exists() else []

    def rg(pattern):
        p = subprocess.run(["rg", "--no-config", "--no-messages", "-n", "--no-heading", "--with-filename", "--color",
                            "never", "-e", pattern, "--", *files], cwd=repo, env=env, capture_output=True)
        if p.returncode not in (0, 1):
            return None, None, p.stderr.decode(errors="replace")[:300]
        hits, binary = set(), set()
        for raw in p.stdout.split(b"\n"):
            text = raw.decode(errors="replace").rstrip("\r")
            m = re.match(r"^(.+?):(\d+):", text)
            if m and m.group(1) in fileset:
                hits.add((m.group(1), int(m.group(2))))
                continue
            m = re.match(r"^(?:Binary file )?(.+?)(?:: binary file matches.*| matches.*)$", text)
            if m and m.group(1) in fileset:
                binary.add(m.group(1))
        return hits, binary, None

    def vgrep(pattern):
        p = subprocess.run([str(vepo), "grep", "chk", pattern, "--max", MAXM], cwd=repo, env=env, capture_output=True)
        err = p.stderr.decode(errors="replace")
        if p.returncode not in (0, 1) or "truncated" in err:
            return None, f"rc={p.returncode} {err[:300]}"
        hits = set()
        for raw in p.stdout.decode(errors="replace").split("\n"):
            m = LINE.match(raw)
            if m and m.group(1) in fileset:
                hits.add((m.group(1), int(m.group(2))))
            elif raw.strip():
                # A continuation of a line that contained a carriage return or similar; keep for the record.
                stray.append(raw[:120])
        return hits, None

    fileset = set(files)
    binaries = {f for f in files if is_binary(repo / f)}
    result = dict(repo=name, tracked_files=len(files), binary_files=sorted(binaries), passes={}, patterns=[])
    reference = {}
    for pattern, note in PATTERNS:
        reference[pattern] = rg(pattern)
    for which in ("cold", "warm"):
        stray = []
        before = index_files()
        rows = {}
        for pattern, note in PATTERNS:
            rows[pattern] = vgrep(pattern)
        result["passes"][which] = dict(index_files_before=before, index_files_after=index_files(), stray_lines=len(stray),
                                       stray_sample=stray[:5])
        for pattern, note in PATTERNS:
            rg_hits, rg_binary, rg_err = reference[pattern]
            v_hits, v_err = rows[pattern]
            row = dict(pattern=pattern, note=note, when=which)
            if rg_err or v_err:
                row.update(status="error", rg_error=rg_err, vepo_error=v_err)
            else:
                rg_files = {f for f, _ in rg_hits} | rg_binary
                v_files = {f for f, _ in v_hits}
                only_rg, only_v = sorted(rg_files - v_files), sorted(v_files - rg_files)
                text_only_rg = [f for f in only_rg if f not in binaries]
                line_only_rg = sorted(x for x in rg_hits - v_hits if x[0] not in binaries)
                line_only_v = sorted(v_hits - rg_hits)
                row.update(rg_files=len(rg_files), vepo_files=len(v_files), rg_lines=len(rg_hits), vepo_lines=len(v_hits),
                           only_rg=only_rg, only_vepo=only_v,
                           only_rg_binary=[f for f in only_rg if f in binaries],
                           lines_only_rg=len(line_only_rg), lines_only_vepo=len(line_only_v),
                           lines_only_rg_sample=line_only_rg[:8], lines_only_vepo_sample=line_only_v[:8],
                           status="agree" if not text_only_rg and not only_v and not line_only_rg and not line_only_v
                           else "FILES DIFFER" if text_only_rg or only_v else "LINES DIFFER")
            result["patterns"].append(row)
        if which == "cold":
            # Wait for the background index build: no vepo process and a stable index directory.
            deadline, stable, last = time.time() + 300, 0, None
            while time.time() < deadline and stable < 6:
                time.sleep(0.5)
                busy = subprocess.run(["pgrep", "-x", "vepo"], capture_output=True).returncode == 0
                now = index_files()
                stable = stable + 1 if (not busy and now == last) else 0
                last = now
            result["index_wait_s"] = round(300 - (deadline - time.time()), 1)
    (out / f"{name}.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--vepo", type=Path, required=True)
    p.add_argument("--work", type=Path, required=True)
    p.add_argument("--ripgrep", type=Path, required=True, help="a git clone holding ripgrep's source")
    args = p.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=False)
    vepo = args.vepo.resolve()
    (work / "gitconfig").write_text("[user]\n\tname = bench\n\temail = bench@example.invalid\n[init]\n\tdefaultBranch = main\n")
    (work / "home").mkdir()

    def env_for(name):
        base = work / f"vepo-{name}"
        return dict(os.environ, HOME=str(work / "home"), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(work / "gitconfig"),
                    VEPO_NO_SHIM="1", VEPO_SKELETON_DIR=str(base / "skeletons"), VEPO_CACHE_DIR=str(base / "cache"),
                    VEPO_INDEX_DIR=str(base / "index"), VEPO_DEP_CACHE_DIR=str(base / "deps"))
    env = env_for("synthetic")
    synth = work / "synthetic"
    count, planted = make_synthetic(synth)
    sh(synth, "git", "init", "-q", env=env)
    sh(synth, "git", "add", "-A", env=env)
    sh(synth, "git", "commit", "-qm", "synthetic", env=env)
    (work / "planted.json").write_text(json.dumps(planted, indent=1) + "\n")
    results = [run_repo("synthetic", synth, vepo, env, work)]
    env = env_for("ripgrep")
    src = work / "ripgrep-src"
    sh(work, "git", "clone", "-q", "--no-hardlinks", args.ripgrep.resolve(), src, env=env)
    results.append(run_repo("ripgrep", src, vepo, env, work))
    versions = dict(vepo=sh(work, vepo, "--version").stdout.decode().strip(),
                    rg=sh(work, "rg", "--version").stdout.decode().splitlines()[0])
    print(json.dumps(versions))
    bad = 0
    for r in results:
        print(f"\n== {r['repo']}: {r['tracked_files']} tracked files, {len(r['binary_files'])} with NUL bytes; "
              f"index wait {r.get('index_wait_s')} s")
        for which, info in r["passes"].items():
            print(f"   {which}: index files before {len(info['index_files_before'])}, after {len(info['index_files_after'])}; "
                  f"unparsed output lines {info['stray_lines']} {info['stray_sample']}")
        for row in r["patterns"]:
            if row["status"] == "agree":
                extra = f" (rg also lists binary {row['only_rg_binary']})" if row.get("only_rg_binary") else ""
                print(f"   ok    {row['when']:4} {row['pattern']!r}: {row['rg_files']} files, {row['rg_lines']} lines{extra}")
            else:
                bad += 1
                print(f"   {row['status']} {row['when']} {row['pattern']!r} ({row['note']}): "
                      + json.dumps({k: v for k, v in row.items() if k not in ("pattern", "note", "when", "status")},
                                   ensure_ascii=False))
    print(f"\nDISAGREEMENTS_OR_ERRORS={bad}")
    shutil.rmtree(synth / "big", ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
