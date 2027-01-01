# Two-wave verification of a worker's routing hint

A worker checks an ordered panel of independent three-stage paths. At each stage it compares a saved Python file's syntax result with the expected fault flag. A match emits zero. A discrepancy emits one and selects the alternate file at the next stage. The result records all three bits on each path.

The worker can send a short bit string so that a verifier recovers every result in two logical waves with one extra file selection in total. The verifier receives the panel, expectations and full Vepo revision IDs separately from the hint. It checks its own observations and can discard a false hint. The hint alone does not identify the panel or authenticate the sender.

## Example

Run with Python 3.13 in `research/foundations`. The example uses synthetic labels.

```python
from reads import Source
from witness import Probe, prepare, verify, length

def probe(i, j):
    return Probe(Source("a"*64, f"job_{i}_{j}.py"))

panel = tuple(tuple(probe(i, j) for j in range(5)) for i in range(5))

def inspect(delta, names):
    faults = {"job_0_0.py", "job_0_2.py", "job_4_1.py"}
    return {name: name in faults for name in names}

worker = prepare(panel, inspect)
checked = verify(panel, worker.hint, inspect)
assert len(worker.hint) == length(5) == 3
assert checked.states == worker.states
assert checked.states[0] == (1, 1, 0)
assert tuple(map(len, checked.batches)) == (9, 7)
```

For native use run at the Slot root with `PYTHONPATH="$PWD/research/foundations"`. Omit the inspector argument to use Vepo syntax on full saved revision IDs and ordinary, nonexecutable, relative Python paths. A custom inspector must return one stable named Boolean per file for that revision. True denotes a syntax fault. The expected flag in each Probe defaults to false. This checks only the specified syntax expectations.

## Protocol

* The panel is a tuple of 1 to 4096 paths. Each path is a five-tuple of probes in order root, middle for zero, middle for one, last for zero, last for one. Results and batches use zero-based indices. The batch coordinates are path index and probe position.
* `prepare` evaluates all roots, then the chosen middle entries, then the chosen terminal entries. Send only the hint to the verifier. `verify` needs no worker data besides this bit string. Each call has its own cache of revision and file pairs. A repeated file can have different expected flags. CLI requests group by revision with at most 64 files per call. Batches specify independent work and are issued synchronously.
* A valid hint for t paths has t + 1 − floor(log₂(t+3)) bits. They are represented as a string of ASCII zeros and ones, with no packing or framing implied. One path uses an empty string. Accepting verification uses exactly 3t+1 logical entries. File reuse may reduce native reads. A malformed or inconsistent hint raises `Rejected`. Invalid inputs, bad native receipts and read failures stop verification. An exception gives no verified result.
* A hint for another panel may happen to work. The checker always recomputes the actual trace for the caller's panel. The cost excludes transmitting that panel, the syntax observations during worker preparation and any transport overhead.

## How one extra entry helps

Put r=floor(log₂(t+3)) and n=2^r−4. The first n root bits have four positions per nonzero (r−2)-bit column. Position i has column 1+floor(i/4) and tag i modulo four. Reserve path n. Send later root bits verbatim.

Compute the bitwise XOR of the columns of all set bits in the prefix. If nonzero, flip one bit in that column. Choose its tag so that the high bit gives the reserved middle result and the low bit gives the parity of the first n middle results. The new prefix has column XOR zero. Omit the first copy of each power-of-two column since the verifier can reconstruct those bits from the others.

The verifier reads the roots and requests each middle entry at its predicted address except on the reserved path. With no mismatch it can read both terminal alternatives on that path. With one prefix mismatch it knows the tag and the other prefix middle values. It can predict both missing middle values and request all terminal entries while checking both predictions. A wrong guess never supplies a returned value. This gives an exact fixed-bit optimum for arbitrary independent binary table entries under two waves and one extra probe. Shared files or restricted outcomes may allow further compression.
