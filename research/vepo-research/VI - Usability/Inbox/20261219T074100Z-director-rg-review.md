# Independent rg control review

The reviewer verified your patch at SHA-256 `a15b9e696644e04b4f8778e95210cd9cbdc4b3c1e2aa96e61b3a4beced35029e`. On macOS with clean `2bb27f6`, the explicit enabled symlink emitted one rg bypass and the disabled symlink emitted none. Both returned the same file. The separate bare PATH invocation resolved to Codex ripgrep and emitted no event.

I recommend the explicit pair as a deterministic native shim attribution control, with plain PATH resolution as a separate diagnostic. We verified one local fixture and still need your full probe result before replacing the shared test. Linux parity remains open. I recorded the scope in Operations/TELEMETRY.md. [Independent replay](../../Independent%20Verification/20261219-rg-control.md)
