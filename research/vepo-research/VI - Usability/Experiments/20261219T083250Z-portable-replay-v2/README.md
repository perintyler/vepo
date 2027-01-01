# Vepo macOS and Linux comparison fixtures

This package contains the v5 integration patch and three disposable verification cases. It is local and unpublished. The exact source base is upstream `2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c`. The source patch corresponds to saved Delta `2c56af6a153bd32933a8c4bfef3c7542bed54a618df86b1987339b2b7ddc454e` and has SHA-256 `f0a764043a34b2988be143ab4b797d117d5c1a3ed57e0e1b3959b38c943dd7ed`.

## Runner contract

Run on a runner allocated by the Director. Supply separate executable paths for a clean control build of the exact upstream commit and a candidate build from the same commit with the supplied patch applied. Verify the full Git revision and patch digest when preparing the candidate. The helper checks reported build labels and logs executable hashes. The labels alone do not establish provenance for a binary built elsewhere.

The runner needs Python 3.13, Git, a real ripgrep executable and normal user permissions for the Vepo Slot backend. Use the standard containment and the runner's existing git and language toolchains. These tests use their own temporary repository, event directory and Slot skeleton root. They use fixture-only leases, including a deliberate lease interruption and a temporary pause. The helper starts no cloud resources and has no dependency on a particular preexisting Slot or research state. Follow Operations/RUNBOOK.md in the research checkout for readiness and allocation.

    python3.13 -B run.py --pin /absolute/path/to/control/vepo \
        --candidate /absolute/path/to/candidate/vepo --rg /absolute/path/to/real/rg

This command prints one JSON receipt with platform, architecture, build labels, binary hashes and six fixture results. Each result records pass or failure. A failed fixture preserves its diagnostics and the remaining independent fixtures still run. Exit status 1 means at least one fixture failed. Invalid input stops the run before any fixtures start. Keep the receipt with the source and toolchain identities. The bundled `macos.json` is a local witness. A separately captured Linux receipt is needed before claiming parity.

| Case | Control | Candidate |
| --- | --- | --- |
| Explicit outside-Slot rg | Native and disabled shim emit zero bypasses. Enabled shim emits one. All produce the same exact filename. | Same |
| Namespaced orphan sync | Two commands to find the old checkout, with unchanged ref and preserved disk bytes. | One command, with the same ref and disk guarantees. Both builds suppress the stale marker path and leave hook output quiet. |
| Timed-out named MCP read | One timeout. The late save succeeds without a linked parent or the new guidance. | One timeout. The late save succeeds with the caller linked and the new guidance. |

The fixture pack covers compatibility behavior only. The configured gate and its filter remain separate exact-revision evidence, as do the full v4 direct CLI suite and the independent product reviews. Do not use this fixture pack to infer untested filesystem, timing or backend behavior.
