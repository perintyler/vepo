set -eu
D=$(dirname "$(dirname "$0")")
for n in M MP PL LW WC
do
  echo "$n"
  git apply --numstat "$D/inputs/$n.patch" | cut -f3 | LC_ALL=C sort
  echo "shared paths"
  LC_ALL=C comm -12 <(git apply --numstat "$D/inputs/$n.patch" | cut -f3 | LC_ALL=C sort) <(git diff --name-only 866f930d 7f0ad9d2 | LC_ALL=C sort)
  grep -E '^[+-](mod [a-z_]+;|fn [a-z_0-9]+\(\)|boundary!\(paths_)' "$D/inputs/$n.patch" || :
done
