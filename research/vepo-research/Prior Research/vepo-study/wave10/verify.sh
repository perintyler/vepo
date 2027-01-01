set -e
python3.13 -B pack.py
t=$(mktemp -d "../replay10.XXXXXXXX")
echo "$t"
python3 -m zipfile -e ../research-v10.zip "$t"
cd "$t/vepo-study"
shasum -a 256 -c SHA256SUMS >../check
wc -l ../check
python3.13 -B wave10/reproduce.py "$@"
