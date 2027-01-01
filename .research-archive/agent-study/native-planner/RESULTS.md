# Vepo native planner

Local Delta `seek-combined` at 6e7c2584d239 on d6036f2. The original lab stored a debug CLI here. This archive excludes binaries. The seven files under source/ were read back from the composed Delta and matched the build inputs byte for byte.

## Original local commands

These commands document the original private workspace. The demo is part of [PR #70](https://github.com/perintyler/vepo/pull/70). The second script uses the lab's stored historical Deltas and fixture files. It writes new reports into a fresh temporary directory.

```sh
source env.sh
D="$LAB/native-planner"
python3 -IB "$D/experiment-search-demo.py" --vepo "$D/vepo"
export W="$(mktemp -d)"
cp "$D/vepo" "$W/vepo"
python3 -IB "$D/history.py"
vepo check seek-combined -- 'experiment::'
```

## Evidence

* The five-change fixture masks one failing pair and contains two independent failures. The script computed minimal failures directly from all 32 outcomes and compared them with search. Both found A+B, C, D. Search ran 10 checks in 11.37 s and pruned 22 combinations from consideration for minimality. Exhaustive took 13.73 s. Resume reused all 10 in 10.72 s. An interaction-only control found A+B in 26 checks. All timing samples are single runs on a shared Mac with a debug build.
* The PR #67 fixture reintroduces a classifier defect alongside an unrelated change. The check compiles the extracted Rust classifier and assertions, including extra cases. Search isolated the defect. Drop and exit failed, guard and restore passed twice. The first passing alternative in caller order was guard. The first run took 23.64 s and the resumed run took 17.40 s. All four diagnostic log IDs matched across runs and all twelve repair check and replay log IDs were distinct.
* 19 unit and 12 integration tests passed. The filtered Vepo gate passed formatting, CLI Clippy and filtered tests. See fourth.log and check.log. Vepo warned the host lockfile differed. The broader repository environment remains unresolved.
* telemetry.jsonl contains the seven experiment invocations for bench.json, history.json and resumed.json. The lab trace retains subsequent controls.

## Interpretation

The planner saves checks. It does not establish general speedups, semantic equivalence, or clean Linux rebuilds. The caller supplies full alternative Deltas, a trusted deterministic check and an external context fingerprint for reuse. A passing alternative may remove desired behavior if the check omits it. The synthetic alternative intentionally tests selection only. Reuse requires a compatible local report and logs. There is no automatic repository-wide evidence index or repair generator.

## Follow-up control

On a fresh fixture, search without a reuse context took 1.40 s for 10 checks. Exhaustive without a context took 6.31 s for 32 checks. Enabling context for the same 10 checks took 7.45 s. See control.py and control.log. Profile identity hashing and evidence sealing in release builds before enabling reuse by default. These three runs do not isolate a specific function.
