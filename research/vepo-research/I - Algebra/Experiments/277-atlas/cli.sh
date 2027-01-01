set -eu
evidence="$(dirname "$0")"
control="$evidence/../264-portfolio/workflow.json"
id=5a7968155e1c9fea82aa4f4d977681493b1159f54080a9ce93707b8f26f628ae
run_atlas_case() {
  name=$1
  shift
  vepo run --no-capture "$id" -- python3.13 -B research/delta-algebra/atlas.py "$control" "$@" > "$evidence/$name.json" 2> "$evidence/$name.err"
}
run_atlas_case compile
cmp "$evidence/report.json" "$evidence/compile.json"
run_atlas_case check --check "$evidence/compile.json"
cmp "$evidence/report.json" "$evidence/check.json"
run_atlas_case route --check "$evidence/compile.json" --choose 7 1 2 1 1
if run_atlas_case reject --check "$evidence/broken.json"; then exit 1;else echo "$?" > "$evidence/rejected.txt";fi
grep -F 'frontier incomplete or infeasible' "$evidence/reject.err"
for task in compile check route reject;do tail -3 "$evidence/$task.err";done
