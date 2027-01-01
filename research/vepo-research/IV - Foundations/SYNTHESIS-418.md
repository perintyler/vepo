# What a diagnostic stores and what its measurement costs

F411. split_policy.py builds bounded-action diagnostic schedules and rational menus with joint answer checking. 358 direct tests and guide passed. Syntax clean on 144 Python files, configured formatting only with Cargo.lock environment warning.

F412–413. Full state and reading telemetry and noisy score differences have different statistical costs. The F412 family takes quadratic raw samples, cubic adaptive Gaussian score samples, and a logarithmic premium without feedback. With fixed R batches the leading cost is proportional to the R-fold iterated logarithm. This stipulates a measurement interface.

F414. Reusing changed-site summaries from a baseline can improve on direct pointer probes. With one site, arbitrary and nested record families have exact but different capacities. Storage and invalidation cost are independent controls.

F415–418. At two memberships per site and two parallel read batches, up to two edits give quadratic capacity versus three-halves power without feedback. At leading capacity a record per three sites suffices and is necessary. Three edits force a private OR record per site. Ternary answers allow half storage through three edits, and even exact counts lose the leading storage saving at four. These are zero-error fixed index results without hidden native access.

Saved 0000cc309fc0b4066a59bdc600cb4dbef0c5507a765eb16ff2ee6dee57d84bae, base d6036f206787580a4b0f6d8548b43e1579589ecf. verify-through418.py --recent checked F08–418 freezes, 879 ledger rows, 215 immutable paths, seven recent replays with 2876754 allowance. F413 use corrected.py. F228 scope stop, prior errata and resource notes unchanged.
