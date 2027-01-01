"""Independent CLI regression checks for disposable remote fixtures. See docs/SLOT_CORRECTNESS.md."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


# Run in the checked tree. Keep the expected contents entirely outside this process.
OBSERVE = r"""
import json, os, stat
from pathlib import Path

def observe(root):
    for path in sorted(root.iterdir()):
        mode = path.lstat().st_mode
        if stat.S_ISDIR(mode):
            yield from observe(path)
        elif stat.S_ISLNK(mode):
            yield str(path), ["link", os.readlink(path)]
        elif stat.S_ISREG(mode):
            yield str(path), ["exec" if mode & 0o111 else "file", path.read_bytes().hex()]
        else:
            raise RuntimeError("unexpected entry " + str(path))

root = Path("src")
if root.is_symlink():
    raise RuntimeError("source directory replaced by symlink")
print(json.dumps(dict(observe(root)), sort_keys=True))
"""


# Same source edit in all cases. Only the final mtime differs between controls.
WRITE = r"""
from pathlib import Path
import os, sys
p = Path("src/task.txt")
s = p.stat()
assert p.read_bytes() == b"base\n"
p.write_bytes(b"edit\n")
mtime = s.st_mtime_ns + int(sys.argv[1])
os.utime(p, ns=(s.st_atime_ns, mtime))
assert p.stat().st_size == s.st_size and p.stat().st_mtime_ns == mtime
assert p.read_bytes() == b"edit\n"
"""


def file(data, executable=False):
    return ["exec" if executable else "file", data.hex()]


BASE = {
    "src/task.txt": file(b"base\n"),
    "src/other.txt": file(b"keep\n"),
    "src/version.txt": file(b"v001\n"),
    "src/link": ["link", "task.txt"],
}


class SlotCorrectness(unittest.TestCase):
    maxDiff = None

    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="sc-")
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.repo = self.home / "repo"
        (self.repo / "src").mkdir(parents=True)
        self.env = dict(
            PATH=os.environ["PATH"], HOME=str(self.home), TMPDIR=str(self.home),
            GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="Fixture", GIT_COMMITTER_NAME="Fixture",
            GIT_AUTHOR_EMAIL="test@example.invalid", GIT_COMMITTER_EMAIL="test@example.invalid",
            VEPO_DATA_DIR=str(self.home / "data"), VEPO_SKELETON_DIR=str(self.home / "pool"),
            VEPO_LEASE_AUTOSAVE_SECS="0", VEPO_NO_SHIM="1", VEPO_EVENTS="off",
        )
        self.git(self.repo, "init", "-q", "-b", "main")
        (self.repo / ".gitignore").write_bytes(b".vepo/\n.env\n")
        for rel, (kind, value) in BASE.items():
            path = self.repo / rel
            if kind == "link":
                path.symlink_to(value)
            else:
                path.write_bytes(bytes.fromhex(value))
        self.commit_fixture("base")
        self.assert_tree(self.repo, BASE)
        self.vepo("init")
        self.active = set()
        self.addCleanup(self.stop_leases)

    def command(self, *args, cwd=None, data=None, env=None, code=0):
        result = subprocess.run(
            args, input=data or b"", capture_output=True, timeout=90,
            cwd=cwd or self.repo, env={**self.env, **(env or {})},
        )
        details = f"{args[:5]} exited {result.returncode}\n{result.stdout!r}\n{result.stderr!r}"
        if code is None:
            self.assertGreater(result.returncode, 0, details)
        elif isinstance(code, tuple):
            self.assertIn(result.returncode, code, details)
        else:
            self.assertEqual(result.returncode, code, details)
        return result

    def git(self, cwd, *args):
        return self.command("git", *args, cwd=cwd).stdout

    def commit_fixture(self, label):
        self.git(self.repo, "add", ".gitignore", "src")
        self.git(self.repo, "commit", "-q", "-m", label)

    def vepo(self, *args, **kwargs):
        return self.command(self.binary, *args, **kwargs)

    def create(self, owner, **kwargs):
        path = self.vepo("slot", "create", owner, **kwargs).stdout.decode().strip()
        self.active.add(owner)
        return self.checked_dir(path)

    def checked_dir(self, path):
        folder = Path(path).resolve(strict=True)
        self.assertIn(self.home, folder.parents)
        self.assertNotEqual(folder, self.repo)
        return folder

    def release(self, owner):
        result = self.vepo("slot", "remove", owner)
        self.active.remove(owner)
        return result

    def stop_leases(self):
        for owner in list(self.active):
            # Only this disposable fixture may be discarded after a failed assertion.
            self.vepo("slot", "remove", owner, "--discard-staged", "--no-capture")

    def assert_tree(self, cwd, expected):
        out = self.command(sys.executable, "-I", "-B", "-c", OBSERVE, cwd=cwd).stdout
        self.assertEqual(json.loads(out), expected, str(cwd))

    def assert_verified(self, owner, expected, base=None, probe=OBSERVE, code=0):
        out = self.vepo("verify", owner, "--json", "--", sys.executable, "-I", "-B",
                        "-c", probe, code=(0, code))
        record = json.loads(out.stdout)
        log = self.vepo("logs", record["log_id"], "--stream", "stdout")
        self.assertEqual(json.loads(log.stdout), expected,
                         f"verify {owner} reported {record['verdict']} (exit {out.returncode}, expected {code})")
        self.assertEqual(out.returncode, code)
        self.assertEqual(record["exit_code"], code)
        self.assertEqual(record["verdict"], "failed" if code else "passed")
        if base is not None:
            self.assertEqual(record["pinned_base_oid"], base)

    def test_verify_distinguishes_bases_and_dirty_primary(self):
        first = self.git(self.repo, "rev-parse", "HEAD").decode().strip()
        self.vepo("new", "older")
        (self.repo / "src/version.txt").write_bytes(b"v002\n")
        self.commit_fixture("second")
        second = self.git(self.repo, "rev-parse", "HEAD").decode().strip()
        self.vepo("new", "newer")
        self.vepo("edit", "older", "src/task.txt", "--stdin", data=b"aaaa\n")
        self.vepo("edit", "newer", "src/task.txt", "--stdin", data=b"bbbb\n")
        (self.repo / "src/task.txt").write_bytes(b"host\n")
        newer = {**BASE, "src/version.txt": file(b"v002\n")}
        old_tree = {**BASE, "src/task.txt": file(b"aaaa\n")}
        new_tree = {**newer, "src/task.txt": file(b"bbbb\n")}
        # The same command must fail on newer even after passing on older.
        probe = OBSERVE + "raise SystemExit(0 if Path('src/task.txt').read_text().strip() == 'aaaa' else 41)"
        self.assert_verified("older", old_tree, first, probe)
        self.assert_verified("newer", new_tree, second, probe, code=41)
        self.assert_verified("older", old_tree, first, probe)
        self.assert_tree(self.repo, {**newer, "src/task.txt": file(b"host\n")})

    def test_same_base_handoff_with_dirty_sibling(self):
        peer = self.create("peer")
        (peer / "src/task.txt").write_bytes(b"peer\n")
        peer_tree = {**BASE, "src/task.txt": file(b"peer\n")}
        first = self.create("alpha")
        self.assertNotEqual(first, peer)
        self.assert_tree(first, BASE)
        (first / "src/task.txt").write_bytes(b"aaaa\n")
        (first / "src/note.txt").write_bytes(b"note\n")
        alpha = {**BASE, "src/task.txt": file(b"aaaa\n"), "src/note.txt": file(b"note\n")}
        self.release("alpha")
        second = self.create("beta")
        self.assert_tree(second, BASE)
        self.assert_tree(peer, peer_tree)
        (second / "src/task.txt").write_bytes(b"bbbb\n")
        self.release("beta")
        again = self.create("alpha")
        self.assert_tree(again, alpha)
        self.assert_tree(peer, peer_tree)
        self.release("alpha")
        self.release("peer")
        self.assert_verified("alpha", alpha)
        self.assert_verified("beta", {**BASE, "src/task.txt": file(b"bbbb\n")})
        self.assert_verified("peer", peer_tree)
        self.assert_tree(self.repo, BASE)
        self.assertEqual([first, second, again], [first] * 3, "reuse was not exercised")

    def test_same_size_preserved_mtime_capture(self):
        slot = self.create("alpha")
        self.vepo("slot", "sync", "alpha")
        path = slot / "src/task.txt"
        before = path.stat()
        path.write_bytes(b"edit\n")
        os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns))
        self.assertEqual(path.stat().st_mtime_ns, before.st_mtime_ns)
        self.assertEqual(path.stat().st_size, before.st_size)
        self.vepo("slot", "sync", "alpha")
        self.assertEqual(self.vepo("read", "alpha", "src/task.txt").stdout, b"edit\n")
        self.release("alpha")
        edited = {**BASE, "src/task.txt": file(b"edit\n")}
        self.assert_verified("alpha", edited)
        self.assert_tree(self.create("alpha"), edited)
        self.release("alpha")
        self.assert_tree(self.repo, BASE)

    def check_one_shot(self, offset):
        self.vepo("new", "alpha")
        ran = self.vepo("run", "alpha", "--", sys.executable, "-I", "-B", "-c", WRITE, str(offset))
        self.assert_tree(self.repo, BASE)
        self.assertEqual(self.vepo("read", "alpha", "src/task.txt").stdout, b"edit\n", ran.stderr)
        self.assert_verified("alpha", {**BASE, "src/task.txt": file(b"edit\n")})

    def test_one_shot_changed_mtime_control(self):
        self.check_one_shot(2_000_000_000)

    def test_one_shot_preserved_mtime_capture(self):
        self.check_one_shot(0)

    def check_verification_isolation(self, offset, distinct=False):
        for owner in ("alpha", "beta"):
            self.vepo("new", owner)
        expected = dict(BASE)
        if distinct:
            self.vepo("edit", "beta", "src/version.txt", "--stdin", data=b"beta\n")
            expected["src/version.txt"] = file(b"beta\n")
        self.vepo("verify", "alpha", "--", sys.executable, "-I", "-B", "-c", WRITE, str(offset))
        for owner in ("alpha", "beta"):
            self.assertEqual(self.vepo("read", owner, "src/task.txt").stdout, b"base\n")
        self.assert_tree(self.repo, BASE)
        # Beta has no edit. A command requiring Alpha's disposable write must fail.
        probe = OBSERVE + "raise SystemExit(0 if Path('src/task.txt').read_bytes() == b'edit\\n' else 41)"
        self.assert_verified("beta", expected, probe=probe, code=41)

    def test_verify_changed_mtime_control(self):
        self.check_verification_isolation(2_000_000_000)

    def test_verify_preserved_mtime_isolation(self):
        self.check_verification_isolation(0)

    def test_verify_distinct_delta_isolation(self):
        self.check_verification_isolation(0, distinct=True)

    def test_verify_distinct_delta_control(self):
        self.check_verification_isolation(2_000_000_000, distinct=True)

    def test_release_and_reuse(self):
        slot = self.create("alpha")
        (slot / "src/task.txt").write_bytes(b"work\n")
        self.git(slot, "add", "src/task.txt")
        (slot / "src/other.txt").unlink()
        (slot / "src/link").unlink()
        (slot / "src/link").symlink_to("extra.sh")
        extra = slot / "src/extra.sh"
        extra.write_bytes(b"exit 0\n")
        extra.chmod(0o755)
        (slot / ".env").write_bytes(b"LOCAL=alpha\n")
        edited = {**BASE, "src/task.txt": file(b"work\n"), "src/link": ["link", "extra.sh"],
                  "src/extra.sh": file(b"exit 0\n", executable=True)}
        del edited["src/other.txt"]
        self.assert_tree(slot, edited)
        result = self.release("alpha")
        saved = list((self.home / "pool").glob(".recovery-*/.env"))
        self.assertEqual(len(saved), 1, result.stderr)
        self.assertIn(os.fsencode(saved[0].parent), result.stderr)
        self.assertEqual(saved[0].read_bytes(), b"LOCAL=alpha\n")
        beta = self.create("beta")
        self.assert_tree(beta, BASE)
        self.assertFalse(os.path.lexists(beta / ".env"))
        self.assertEqual(self.git(beta, "write-tree"), self.git(self.repo, "rev-parse", "HEAD^{tree}"))
        self.release("beta")
        self.assert_verified("alpha", edited)
        self.assert_tree(self.create("alpha"), edited)
        self.release("alpha")
        self.assert_tree(self.repo, BASE)
        self.assertEqual(beta, slot, "pool assigned a different directory, reuse was not exercised")

    def test_partial_stage_refusal_and_retry(self):
        slot = self.create("alpha")
        path = slot / "src/task.txt"
        path.write_bytes(b"part\n")
        self.git(slot, "add", "src/task.txt")
        path.write_bytes(b"more\n")
        self.vepo("slot", "sync", "alpha")
        refused = self.vepo("slot", "remove", "alpha", code=None)
        self.assertIn(b"stag", refused.stderr.lower())
        self.assertEqual(self.git(slot, "show", ":src/task.txt"), b"part\n")
        self.assert_tree(slot, {**BASE, "src/task.txt": file(b"more\n")})
        self.git(slot, "add", "src/task.txt")
        self.release("alpha")
        self.assert_verified("alpha", {**BASE, "src/task.txt": file(b"more\n")})

    def test_workspace_switch(self):
        for owner in ("alpha", "beta"):
            self.vepo("new", owner)
        first = self.checked_dir(self.vepo("switch", "alpha").stdout.decode().strip())
        (first / "src/task.txt").write_bytes(b"aaaa\n")
        (first / "src/note.txt").write_bytes(b"note\n")
        second = self.checked_dir(self.vepo("switch", "beta").stdout.decode().strip())
        self.assertEqual(second, first)
        self.assert_tree(second, BASE)
        (second / "src/other.txt").write_bytes(b"bbbb\n")
        self.vepo("switch", "alpha")
        self.assert_tree(first, {**BASE, "src/task.txt": file(b"aaaa\n"),
                                 "src/note.txt": file(b"note\n")})
        self.assert_verified("beta", {**BASE, "src/other.txt": file(b"bbbb\n")})
        self.assert_tree(self.repo, BASE)

    def test_native_sync_crash_and_retry(self):
        if not self.debug_hooks:
            self.skipTest("requires --debug-hooks with a debug build")
        hooks = {"VEPO_TEST_HOOKS": "1", "VEPO_TEST_CRASH_SYNC_AFTER": "1"}
        self.vepo("new", "worker")
        self.vepo("fork", "worker", "incoming")
        slot = self.create("worker", env=hooks)
        self.vepo("slot", "sync", "worker")
        writes = {"src/task.txt": b"aaaa\n", "src/other.txt": b"bbbb\n"}
        for rel, value in writes.items():
            self.vepo("edit", "incoming", rel, "--stdin", data=value)
        self.vepo("fork", "incoming", "worker", "--force")
        self.vepo("slot", "sync", "worker", code=None)
        applied = {rel: file(data) for rel, data in writes.items() if (slot / rel).read_bytes() == data}
        self.assertEqual(len(applied), 1, "expected an interrupted update")
        self.assert_tree(slot, {**BASE, **applied})
        self.assertEqual(self.create("worker"), slot)
        expected = {**BASE, **{rel: file(data) for rel, data in writes.items()}}
        for _ in range(2):
            self.vepo("slot", "sync", "worker")
            self.assert_tree(slot, expected)
        self.release("worker")
        self.assert_verified("worker", expected)
        self.assert_tree(self.repo, BASE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vepo", type=Path, required=True, help="path to the CLI under test")
    parser.add_argument("--debug-hooks", action="store_true", help="exercise debug-only fault injection")
    args, selection = parser.parse_known_args()
    SlotCorrectness.binary = args.vepo.resolve(strict=True)
    SlotCorrectness.debug_hooks = args.debug_hooks
    unittest.main(argv=[sys.argv[0], "-v", *selection])


if __name__ == "__main__":
    main()
