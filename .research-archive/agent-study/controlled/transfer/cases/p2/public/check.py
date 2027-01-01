"""Exercise the JJ benchmark lane using command outputs from a fixture."""
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
import git_workflow_bench as bench

with patch.object(bench, "sh", return_value=SimpleNamespace(stdout="M fixture.txt\n")):
    lane = bench.jj_lane("jj", Path.cwd(), {}, [], {"edited": "edited files"})
assert lane.check_status("M fixture.txt\nM intended.py\n", {"intended.py"}) is None
assert lane.check_diff("Modified regular file fixture.txt:\n", set()) is None
assert lane.check_status("M unexpected.txt\n", set()) is not None
assert lane.check_diff("", {"intended.py"}) is not None
assert lane.notes["edited"] != "edited files"
print("The JJ lane excludes the pre-existing modification and still checks real edits.")
