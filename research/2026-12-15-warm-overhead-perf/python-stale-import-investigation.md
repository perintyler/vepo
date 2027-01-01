# Investigation: Intermittent Stale Python Imports Across Unleased `vepo run --no-capture`

**Timestamp (UTC):** 2026-12-15T23:58:32Z  
**Platform:** Rented Mac mini M6 (`rmac`, macOS 27.0 ARM64, APFS, Apple system `/usr/bin/python3` 3.9)  
**Probe script:** [probe_py_stale.py](file:///Users/tyler/repos/vepo/research/2026-12-15-warm-overhead-perf/probe_py_stale.py)  
**Prior evidence:** `/Users/tyler/repos/vepo/research/2026-12-15-planner/{control1.log,mac-final.log,python-no-cache.log}`

---

## 1. Root Cause

The bug is **100% caused by Apple macOS system Python's external bytecode cache** (`sys.pycache_prefix = ~/Library/Caches/com.apple.python/`), **not** by stale source files or in-slot `__pycache__` directories:

1. `py-a` runs on `slot-0` at wall-clock second `T` (`1797379113`):
   - `vepo` writes `slot-0/mypkg/__init__.py` = `WHO = 'from-a'\n` (15 bytes, `int(mtime) = T`).
   - Apple's `/usr/bin/python3` imports `mypkg` and writes bytecode **outside the Slot** at:
     `~/Library/Caches/com.apple.python/<abs-slot-0-path>/mypkg/__init__.cpython-39.pyc`
     with PEP 552 timestamp header `[magic=168627553, bitfield=0, mtime_u32=T, size_u32=15]`.
   - `unmount()` cleans `slot-0`, but never sees `~/Library/Caches/com.apple.python/...`.
2. `py-b` runs on `slot-0` (reused **or** even freshly recreated at the same `slot-0` path!) within the **same wall-clock second `T`**:
   - `vepo` writes `slot-0/mypkg/__init__.py` = `WHO = 'from-b'\n` (15 bytes, `int(mtime) = T`).
   - Verified on disk before `import mypkg`: `disk_src == "WHO = 'from-b'\n"`, `pre_pycaches == []`.
   - Python checks `~/Library/Caches/com.apple.python/<abs-slot-0-path>/mypkg/__init__.cpython-39.pyc`: `int(mtime) == T` and `size == 15` **both match** -> Python loads `py-a`'s stale `.pyc` and prints `from-a`!
3. When `py-a` and `py-b` straddle a 1-second boundary (`int(mtime)` differs), Python recompiles and prints `from-b` — explaining why the failure was intermittent and why `PYTHONDONTWRITEBYTECODE=1` passed.

---

## 2. Controlled Probe Results (`rmac`, `2026-12-15T23:58:32Z`)

| Condition | Stale Imports (`B` printed `from-a`) | `B` Disk Source Correct | Same Slot Path | `A.sec == B.sec` | In-Slot `*.pyc` Before Import |
|---|---:|---|---|---|---|
| **Same-second, reused Slot** (`delay=0s, fresh_slot=False`) | **5 / 5** | 5/5 `True` | 5/5 `True` | 5/5 `True` | `[]` |
| **Delayed, reused Slot** (`delay=1.2s, fresh_slot=False`) | **0 / 3** | 3/3 `True` | 3/3 `True` | 0/3 (`+1s..+2s`) | `[]` |
| **Same-second, fresh Slot** (`delay=0s, fresh_slot=True`, `rm -rf sk.noindex` between A & B) | **3 / 3** | 3/3 `True` | 3/3 `True` (`slot-0`) | 3/3 `True` | `[]` |

Sample stale trial telemetry:
- **A:** `src_size=15`, `src_mtime_ns=1797379113117427461` (`s=1797379113`), `post_pyc_hdr=[168627553, 0, 1797379113, 15]`, `who="from-a"`
- **B:** `disk_src="WHO = 'from-b'\n"`, `src_size=15`, `src_mtime_ns=1797379113169242500` (`s=1797379113`), `pre_pycaches=[]`, `post_pyc_hdr=[168627553, 0, 1797379113, 15]`, `who="from-a"`

---

## 3. Fix

In `crates/vepo-project/src/lib.rs` (`run_in_virtual_checkout`), when the caller has not explicitly set `PYTHONPYCACHEPREFIX`, create a per-run `tempfile::Builder::new().prefix("vepo-pycache-").tempdir()` and inject `PYTHONPYCACHEPREFIX=<dir>` into `eff_env` (cleaned up automatically on drop). This overrides Apple Python's external `~/Library/Caches/com.apple.python/` prefix (and also keeps `__pycache__` out of the Slot on all Python builds), making cross-Delta bytecode collisions impossible even in the same microsecond on the same Slot path.
