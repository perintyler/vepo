#!/usr/bin/env python3
"""Repeatable performance benchmark suite for vepo (core + Gaps 1-7 targets).

usage: python3 scripts/bench.py        (takes no arguments; binary from $VEPO_BIN, else
                                        target/release/vepo of this checkout)
"""

# Keep benchmark/QA runs out of the user's real ~/.local/share/vepo/events
import atexit as _vepo_atexit, os as _vepo_os, shutil as _vepo_shutil, tempfile as _vepo_tempfile
if not _vepo_os.environ.get("VEPO_DATA_DIR"):
    _vepo_data_dir = _vepo_tempfile.mkdtemp(prefix="vepo-bench-data-")
    _vepo_os.environ["VEPO_DATA_DIR"] = _vepo_data_dir
    _vepo_atexit.register(_vepo_shutil.rmtree, _vepo_data_dir, True)

import os, sys, time, subprocess, tempfile, shutil

import bench_guard  # noqa: E402  (scripts/ is on sys.path when run as a script)

VEPO = os.environ.get("VEPO_BIN") or os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "target", "release", "vepo")

def run(cmd, cwd, stdin=None):
    t0 = time.perf_counter()
    r = subprocess.run(cmd, cwd=cwd, input=stdin, capture_output=True, text=True)
    ms = (time.perf_counter() - t0) * 1000
    return r, ms

def main():
    if not os.path.exists(VEPO):
        print(f"Release binary not found at {VEPO}; run `cargo build --release` first.", file=sys.stderr)
        sys.exit(1)

    td = tempfile.mkdtemp(prefix="vepo-bench-suite-")
    try:
        run(["git", "init", "-b", "main"], td)
        run(["git", "config", "user.email", "bench@vepo.local"], td)
        run(["git", "config", "user.name", "vepo-bench"], td)

        os.makedirs(os.path.join(td, "src"), exist_ok=True)
        open(os.path.join(td, ".gitignore"), "w").write("dist/\n")

        # 500-line TS class with 50 methods
        class_lines = ["export class BigService {\n"]
        for i in range(50):
            class_lines.append(f"  method_{i}(x: number): number {{\n    const y = x + {i};\n    return y * 2;\n  }}\n")
        class_lines.append("}\n")
        big_class = "".join(class_lines)
        open(os.path.join(td, "src/big-service.ts"), "w").write(big_class)

        # 1,000-line Markdown file for Tier-2 anchored hunk benchmark
        md_lines = [f"## Section {i}\nParagraph line for section {i} with unique content #{i}.\n\n" for i in range(340)]
        big_md = "".join(md_lines)
        open(os.path.join(td, "DOCS.md"), "w").write(big_md)

        # 10 extra TS files for rebase & compose benchmarks
        for i in range(10):
            open(os.path.join(td, f"src/mod_{i}.ts"), "w").write(f"export function fn_{i}(): number {{ return {i}; }}\n")

        run(["git", "add", "."], td)
        run(["git", "commit", "-m", "initial"], td)

        assert run([VEPO, "init"], td)[0].returncode == 0
        assert run([VEPO, "new", "a"], td)[0].returncode == 0
        assert run([VEPO, "new", "b"], td)[0].returncode == 0

        # Benchmark 1: Class-method CST lift (500-line class)
        edited_class_a = big_class.replace("return y * 2;", "return y * 3;", 1)
        r, ms_class_lift = run([VEPO, "edit", "a", "src/big-service.ts", "--stdin"], td, stdin=edited_class_a)
        assert r.returncode == 0, r.stderr

        # Benchmark 2: 1,000-line Markdown Tier-2 hunk lift
        edited_md_a = big_md.replace("unique content #10.", "UPDATED content #10.")
        r, ms_md_lift = run([VEPO, "edit", "a", "DOCS.md", "--stdin"], td, stdin=edited_md_a)
        assert r.returncode == 0, r.stderr

        # Parallel edits on `b` (different class method + different MD section)
        edited_class_b = big_class.replace("const y = x + 40;", "const y = x + 400;")
        edited_md_b = big_md.replace("unique content #300.", "UPDATED content #300.")
        assert run([VEPO, "edit", "b", "src/big-service.ts", "--stdin"], td, stdin=edited_class_b)[0].returncode == 0
        assert run([VEPO, "edit", "b", "DOCS.md", "--stdin"], td, stdin=edited_md_b)[0].returncode == 0

        # Benchmark 3: Compose (class methods + 1k-line MD hunks -> 0 conflicts!)
        r_comp, ms_comp = run([VEPO, "compose", "a", "b", "--as", "ab"], td)
        assert r_comp.returncode == 0 and "0 conflicts" in r_comp.stdout, r_comp.stdout + r_comp.stderr

        # Benchmark 4: Slot `.git` rev-parse + 100-file artifact cache stash & overlay
        gen_artifacts = "mkdir -p dist && for i in $(seq 1 100); do echo \"export const a=$i;\" > dist/f_$i.js; done && git rev-parse HEAD"
        r_art1, ms_art_build = run([VEPO, "run", "ab", "--", "sh", "-c", gen_artifacts], td)
        assert r_art1.returncode == 0, r_art1.stderr

        r_art2, ms_art_warm = run([VEPO, "verify", "ab", "--", "sh", "-c", "test -f dist/f_100.js && git rev-parse HEAD"], td)
        assert r_art2.returncode == 0, r_art2.stderr

        # Benchmark 5: `vepo rebase` on a 10-file Delta after `main` advances
        assert run([VEPO, "new", "reb"], td)[0].returncode == 0
        for i in range(10):
            run([VEPO, "edit", "reb", f"src/mod_{i}.ts", "--stdin"], td, stdin=f"export function fn_{i}(): number {{ return {i + 100}; }}\n")
        # Advance main
        open(os.path.join(td, "src/upstream.ts"), "w").write("export const upstream = true;\n")
        run(["git", "add", "src/upstream.ts"], td)
        run(["git", "commit", "-m", "upstream advance"], td)
        r_reb, ms_rebase = run([VEPO, "rebase", "reb", "--onto", "HEAD"], td)
        assert r_reb.returncode == 0 and "0 conflicts" in r_reb.stdout, r_reb.stdout + r_reb.stderr

        # Benchmark 6: `vepo serve` live-sync latency
        srv_script = (
            "for i in $(seq 1 50); do "
            "if grep -q 'LIVE_HMR_MARKER' src/mod_0.ts 2>/dev/null; then echo SYNCED; exit 0; fi; "
            "sleep 0.02; done; exit 1"
        )
        p_srv = subprocess.Popen(
            [VEPO, "serve", "reb", "--poll-ms", "50", "--", "sh", "-c", srv_script],
            cwd=td, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        time.sleep(0.15)
        t_hmr0 = time.perf_counter()
        assert run([VEPO, "edit", "reb", "src/mod_0.ts", "--stdin"], td, stdin="export function fn_0(): number { /* LIVE_HMR_MARKER */ return 100; }\n")[0].returncode == 0
        out_srv, err_srv = p_srv.communicate(timeout=10)
        ms_hmr = (time.perf_counter() - t_hmr0) * 1000
        assert p_srv.returncode == 0 and "SYNCED" in out_srv, err_srv

        print("=== VEPO PERFORMANCE BENCHMARK SUITE ===")
        print(f"1. Class-method CST lift (500-line class, CLI):  {ms_class_lift:6.1f} ms")
        print(f"2. Tier-2 anchored hunk lift (1k-line MD, CLI):  {ms_md_lift:6.1f} ms")
        print(f"3. Compose class + 1k-line MD (0 conflicts):     {ms_comp:6.1f} ms")
        print(f"4. Artifact cache (100 dist/*.js) + slot .git:   {ms_art_warm:6.1f} ms ({r_art2.stderr.strip().splitlines()[-1]})")
        print(f"5. vepo rebase (10-file Delta onto new HEAD):    {ms_rebase:6.1f} ms")
        print(f"6. vepo serve live-sync (edit -> HMR visible):   {ms_hmr:6.1f} ms")
        print("ALL BENCHMARK ASSERTIONS PASSED!")
    finally:
        shutil.rmtree(td, ignore_errors=True)

if __name__ == "__main__":
    raise SystemExit(bench_guard.main("bench", main, usage=__doc__))
