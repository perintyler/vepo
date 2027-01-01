# Replaying individual schedules

Select one line at a time on the appropriate remote machine. Resolve the setup in [COMMANDS.md](COMMANDS.md) first. Each command writes a new file. The btrfs row requires the existing rg fixture and temporary area on a btrfs loop mount. On the Mac, use the case-sensitive APFS image for kernel commands. No provisioning or cleanup is included here.

## linux

```sh
python3 -B harness/matched.py rg btrfs/rg --vepo repo/target/release/vepo --work btrfs/tmp --out rerun-btrfs-rg.jsonl --tasks 16 --visits 32 --rounds 1 --methods vepo plain retained --preserve-primary
python3 -B harness/prewarm.py linux linux --vepo repo/target/release/vepo --work tmp --out rerun-crc-off.jsonl --tasks 4 --visits 8 --rounds 1 --methods live vepo plain --no-prewarm --execute
python3 -B harness/prewarm.py linux linux --vepo repo/target/release/vepo --work tmp --out rerun-kernel-noprewarm.jsonl --tasks 4 --visits 32 --rounds 1 --methods vepo --no-prewarm
python3 -B harness/workday_exec.py rg rg --vepo repo/target/release/vepo --work tmp --out rerun-live-rg.jsonl --tasks 4 16 --visits 32 --rounds 2 --methods live vepo plain
python3 -B harness/matched.py linux linux --vepo repo/target/release/vepo --work tmp --out rerun-matched-linux.jsonl --tasks 16 --visits 32 --rounds 1 --methods plain recycled --preserve-primary
python3 -B harness/matched.py rg rg --vepo repo/target/release/vepo --work tmp --out rerun-matched-rg.jsonl --tasks 16 --visits 32 --rounds 1 --methods plain recycled --preserve-primary
python3 -B harness/workday_exec.py vue vue --vepo repo/target/release/vepo --work tmp --out rerun-node.jsonl --tasks 16 --visits 32 --rounds 1 --methods live vepo plain retained --execute
python3 -B harness/matched.py linux linux --vepo repo/target/release/vepo --work tmp --out rerun-repeat-off.jsonl --tasks 4 --visits 8 --rounds 1 --methods vepo --no-prewarm
python3 -B harness/matched.py linux linux --vepo repo/target/release/vepo --work tmp --out rerun-repeat-on.jsonl --tasks 4 --visits 8 --rounds 1 --methods vepo
python3 -B harness/workday_exec.py rg rg --vepo repo/target/release/vepo --work tmp --out rerun-rust.jsonl --tasks 4 --visits 8 --rounds 1 --methods live vepo plain retained --execute
python3 -B harness/prewarm.py rg rg --vepo repo/target/release/vepo --work tmp --out rerun-scale64.jsonl --tasks 64 --visits 128 --rounds 1 --methods vepo retained plain live
python3 -B harness/workday_v1.py linux linux --vepo repo/target/release/vepo --work tmp --out rerun-trial-linux.jsonl --tasks 4 16 --visits 32 --rounds 1 --methods vepo retained recycled sparse plain jj wt
python3 -B harness/workday_v1.py rg rg --vepo repo/target/release/vepo --work tmp --out rerun-trial-rg.jsonl --tasks 1 2 4 16 --visits 32 --rounds 2 --methods vepo retained recycled sparse plain jj wt
python3 -B harness/workday_v1.py vue vue --vepo repo/target/release/vepo --work tmp --out rerun-trial-vue.jsonl --tasks 1 2 4 16 --visits 32 --rounds 2 --methods vepo retained recycled sparse plain jj wt
```

## mac

```sh
python3 -B harness/workday_calls.py linux case.noindex/linux --vepo repo/target/release/vepo --work case.noindex/tmp --out rerun-crc-off.jsonl --tasks 4 --visits 8 --rounds 1 --methods vepo live plain --no-prewarm --execute
python3 -B harness/matched.py vue vue --vepo repo/target/release/vepo --work tmp --out rerun-matched-vue.jsonl --tasks 16 --visits 32 --rounds 1 --methods vepo plain recycled live retained --preserve-primary
python3 -B harness/workday_exec.py vue vue --vepo repo/target/release/vepo --work tmp --out rerun-node-pilot.jsonl --tasks 4 --visits 8 --rounds 1 --methods live vepo retained plain --execute
python3 -B harness/workday_exec.py rg rg --vepo repo/target/release/vepo --work tmp --out rerun-pilot-16.jsonl --tasks 16 --visits 32 --rounds 1 --methods vepo live plain retained sparse
python3 -B harness/prewarm.py rg rg --vepo repo/target/release/vepo --work tmp --out rerun-scale64.jsonl --tasks 64 --visits 128 --rounds 1 --methods vepo retained plain live
python3 -B harness/workday_v1.py linux case.noindex/linux --vepo repo/target/release/vepo --work case.noindex/tmp --out rerun-trial-linux.jsonl --tasks 4 16 --visits 32 --rounds 1 --methods vepo retained recycled sparse plain jj wt
python3 -B harness/workday_v1.py rg rg --vepo repo/target/release/vepo --work tmp --out rerun-trial-rg.jsonl --tasks 1 2 4 16 --visits 32 --rounds 2 --methods vepo retained recycled sparse plain jj wt
python3 -B harness/workday_v1.py vue vue --vepo repo/target/release/vepo --work tmp --out rerun-trial-vue.jsonl --tasks 1 2 4 16 --visits 32 --rounds 2 --methods vepo retained recycled sparse plain jj wt
```
