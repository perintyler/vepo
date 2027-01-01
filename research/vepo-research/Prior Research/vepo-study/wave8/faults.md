# Wave 8 variant scope review

No duplicate semantic faults found. Several variants share a replacement site and exercise different behaviors. The verdicts below address contract and witness scope.

## B

| Variant | Verdict |
| --- | --- |
| `report_each_invalid_parameter` | Borderline. The witness requires a separate diagnosis for each simultaneous invalid parameter. The brief explicitly requires one reason per bad snapshot and asks for a reason when parameters are invalid. It does not expressly require independent parameter reasons in the combined-error case. The substring assertions also fix unspecified wording. |
| `preserve_start_limit_with_invalid_harness_load` | Valid. The start threshold uses CPU count and fraction, and the valid start comparison still applies when harness load is invalid. The brief expressly preserves the valid threshold reason. |
| `keep_exact_rational_limit` | Valid. The finite nonnegative rational inputs are covered by the numeric contract, and an exactly equal reading is quiet. Here the float conversion lowers the threshold. |
| `handle_raised_end_overflow` | Valid fault. Arithmetic raised while forming the end limit must produce a noisy reason. On this fixture the presence of a reason is sufficient, so the current substring is stronger than the contract. |
| `report_bad_snapshot_despite_overflow` | Valid fault. The missing snapshot reading requires its own diagnosis even when the start limit also overflows. The witness can require two reasons without fixing their wording. |
| `accept_mapping_snapshots` | Outside the strict contract. The public signature specifies a `dict` snapshot, and the brief does not promise arbitrary `Mapping` support. `MappingProxyType` succeeds through a broader reference implementation. |

## Q

| Variant | Verdict |
| --- | --- |
| `finite_fractional_timing` | Valid. A row with positive, finite fractional timings must remain accepted. |
| `zero_run_duration` | Valid. The existing nonnegative run-duration range includes zero. |
| `wall_time_must_exceed_selection_time` | Valid. Existing range checks require wall time to exceed selection time strictly. |
| `nonzero_trial_uses_shifted_schedule` | Valid. A valid trial-one flaky schedule has a different injection phase from trial zero. |
| `successful_audit_does_not_replace_earlier_success` | Valid. A successful final audit cannot satisfy the separate requirement for a pre-audit success on the chosen tree. |
| `flake_checks_must_form_complete_quorums` | Valid. Four selection checks satisfy the count and minimum but cannot form complete groups of three. |

## R

| Variant | Verdict |
| --- | --- |
| `negative_below_resolution` | Valid. A negative fractional microsecond requires rejection even though truncation would produce zero. |
| `round_before_truncation` | Valid. The brief preserves direct truncation. Pre-rounding changes the result on the chosen input. |
| `cap_at_platform_integer_size` | Valid. A finite scaled timing remains representable as a Python integer above the host index size. |
| `reject_container_timing` | Valid. The unconvertible JSON object exercises the specified fallback to zero through `TypeError`. |
| `nan_string_as_missing` | Valid. A string convertible to NaN is explicitly malformed. The supplied tests cover other nonfinite inputs. |
| `boolean_as_missing` | Valid. The brief explicitly preserves normal float conversion, which maps legacy `true` to one millisecond. |

## P

| Variant | Verdict |
| --- | --- |
| `ancestor_walk_stops_after_parent` | Valid. The three-node cycle probes exclusion beyond the immediate parent, outside the two-node cycle already exercised. |
| `seen_ancestor_bypasses_exclusion` | Valid. The current snapshot's ancestry exclusion is unconditional, including a PID that was previously tracked. |
| `equal_counter_discards_baseline` | Valid. An unchanged pre-window CPU counter contributes zero for the window. |
| `reset_compares_with_lifetime_start` | Valid. A drop against the prior sample while still above the original baseline exercises the specified reset comparison. |
| `previous_daemon_stays_detached_under_root` | Valid. The current tree determines detached membership. Already charged detached CPU remains, RSS counts once, and no detached work remains live. |
| `quiet_rejects_exact_cpu_limit` | Valid under the brief's explicit instruction to preserve existing quiet logic, which accepts equality. The `quiet_at` docstring's word “under” alone would leave the boundary in doubt. |
