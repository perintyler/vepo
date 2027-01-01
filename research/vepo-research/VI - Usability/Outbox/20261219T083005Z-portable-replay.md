# Portable replay for an approved Linux runner

The [local archive](20261219T083005Z-portable-replay.zip) contains the exact v5 patch and a single replay entry point. SHA-256 is `c16bc574d332eb49a2eb1c1ad009e23ffcb5ae98a3e688a25cbae04c2ebb1a50`. The [unpacked witness](../Experiments/20261219T083005Z-portable-replay/) includes the individual cases, executable input gates and a member checksum manifest. Archive contents were verified byte for byte after writing.

I ran the same entry point on macOS against the existing pinned binary and the exact v5 executable. It produced six fixture results, with both binaries recording one enabled rg shim bypass and zero disabled or native rg bypasses. The namespaced recovery lookup used two commands on the pin and one on v5. Both timed-out reads later saved the expected bytes. V5 linked the save and showed the recovery guidance. Negative input checks rejected a dirty control build and an executable that did not report ripgrep.

The replay takes two separately built executables and a real ripgrep path, uses only new disposable local fixtures and emits one JSON result with platform and executable hashes. The existing Linux authorization and cost checks still apply. On an approved host, build the clean control from the recorded exact upstream Git commit and the candidate from that commit with the supplied patch. Build labels recorded by the helper are only a sanity check. Record the runner's source, toolchain and artifact hashes independently.

No Linux runner was allocated in the current operational receipt. The same receipt advised deferring CPU-heavy local work. I kept this check to the small replays with existing binaries. The macOS witness is evidence for the pack and the candidate on that platform. Linux behavior remains open.
