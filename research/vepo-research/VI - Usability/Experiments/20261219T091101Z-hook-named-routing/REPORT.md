# Ownership checks for partially bound and implicitly named Slot hooks

The previous generation guard required both an inherited directory and an inherited socket. Dropping either field let a retired hook save a reopened Delta in all four sync and release cases. The two release cases also ended the new lease. The partial-binding change uses the existing session identity when either remaining locator matches the resolved lease. It preserves the socket check for older bindings and shared checkout paths.

A separate control exercised the named sync branch reported in independent review. A synthetic SessionEnd payload named the Delta directly. Against the partial-binding candidate, all three retired bare-name cases advanced the ref, including the complete binding. The final candidate resolves the lease and applies the ownership check for all implicit hook targets. An explicitly named CLI sync still uses its existing fast path.

| Control | Before | Final candidate |
| --- | --- | --- |
| Retired hooks with either locator omitted and an absolute-path payload | 4 ref advances, 2 released leases | 0 ref advances, 0 released leases |
| Retired implicit bare-name sync with either or both locators present | 3 ref advances | 0 ref advances |
| Current, path-only and session-only controls | Existing dispatch | All 20 captured the intended edit, including 10 valid releases |

The complete final replay ran 32 cases. The twelve retired cases all left the ref, pending bytes and live lease intact. An explicit named sync captured the intended edit in a separate fixture. The native hook entry points received synthetic input. The routinely generated Codex payload uses an absolute checkout path.

A session identity needs a matching inherited directory or socket. With neither locator, the existing path-based behavior applies. The initial socket comparison remains usable with both inherited paths when the daemon does not advertise a session. A same-Delta reopen on an older daemon cannot be distinguished by its unchanged socket and checkout alone.

Candidate `vfr-usability-hook-named-routing` at `7f51b3483bd7d7737298400fe79bc76919e313e0a23ce06449f55cbce428df37` is based on exact v5 `2c56af6a153bd32933a8c4bfef3c7542bed54a618df86b1987339b2b7ddc454e` on pinned Git `2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c`. Combined and sequential patch application reproduce all four immutable files and their Git executable flags. Combined patch SHA-256 is `5eb1fad362498327c34d01764b94c331a74bb057da8174fbd7555a641e0e5545`. The candidate macOS executable SHA-256 is `d7f9e0503b90583636a182aece9fabcf5a691c47308d021e12b06260a01c3967`.

Replay complete and partial retired bare-name cases with an already-built candidate, Python 3.13 and Git.

    python3.13 -B replay.py /path/to/candidate-vepo retired 1 sync named
    python3.13 -B replay.py /path/to/candidate-vepo missing_slot 1 sync named
    python3.13 -B replay.py /path/to/candidate-vepo missing_socket 1 remove path

Each replay uses a private remote-free Git repository, disables autosave and observes the ref through its operation log before any named view lookup. [Partial-binding comparison](../20261219T090907Z-hook-partial-binding/REPORT.md)

## Independent review and rollout scope

The Director's independent review confirmed pre-mutation session rejection in the preceding generation candidate and reconstructed its four saved files and executable flags. This follow-up adds evidence for two previously open cases. An old CLI that supplies no session cannot provide same-Delta caller provenance. An old daemon still lacks server-side session rejection. The final change preserves the direct CLI named sync contract. [Prior independent review](../../../Independent%20Verification/20261219-hook-lease-generation.md)

The Linux queue still names the v3 archive for v5. This local candidate and the combined patch are separate handoff inputs.

## Final macOS verification

The exact final candidate passed formatting, all-target Clippy for seven workspace crates and exactly one configured regression. All 36 direct lifecycle tests, three older-daemon release controls and ten existing portable v5 smoke cases passed. The preceding session-generation candidate passed the full CLI package with 502 passes and four ignored. The full package gate was scoped to that preceding revision.
