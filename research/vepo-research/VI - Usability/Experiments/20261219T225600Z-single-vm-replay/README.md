# Sequential replay on a single runner

The run takes the two existing portable archives and three binaries. Build the clean pin once at Git 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c. Apply the v5 patch and retain a separate binary built from that revision. Then apply the hook-ownership patch on top of v5 and retain a third binary. Record the full Git base, both patch hashes, toolchain versions and executable hashes. Follow the two archives' existing requirements for a normal user and supported Unix containment.

    python3.13 -B run-both.py --archives /path/to/archives --output /path/to/new-receipts \
        --pin /path/to/clean/vepo --v5 /path/to/v5/vepo --hook /path/to/hook/vepo --rg /path/to/rg

Pass a fresh output directory. The wrapper checks both archive digests and their manifests before starting either stage. It runs the existing v5 and hook entry points in order and writes their raw JSON and stderr separately. A failing stage leaves its receipt and does not prevent the other stage from running. The combined summary records the outcome and hashes all three binaries. Linux parity requires evidence from the actual allocated Linux runner.

The Director owns the VM reservation. Use one run label on the VM and disks, provider-enforced runtime, delete-on-expiry and boot-disk auto-delete. Retrieve artifacts before the deadline and account for compute, disk, network and related resource charges. The Director can reserve against a documented project forecast when posted spend is unavailable, as authorized in the [operations runbook](../../../Operations/RUNBOOK.md).
