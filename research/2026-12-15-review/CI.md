# CI evidence, 2026-12-15 UTC

Job names link to the original runs. Times come from the GitHub Actions API. Counts cover named results in the logs. PASS is nextest. The separate Linux btrfs run uses cargo test and reports ok. Skipped cases and missing log output are excluded from the counts. The 68a9489 workflow was superseded by e196c7a, which canceled the OS jobs.

| Revision | Job | Start UTC | End UTC | Job outcome | Named test outcomes |
|---|---|---|---|---|---|
| [68a9489](ci-49665849924.json) | [Changed paths](https://github.com/perintyler/vepo/actions/runs/49665849924/job/152976569417) | 2026-12-15T22:41:35Z | 2026-12-15T22:41:41Z | success | — |
| [68a9489](ci-49665849924.json) | [Linux Runtime Isolation (Postgres + Compose + OverlayFS)](https://github.com/perintyler/vepo/actions/runs/49665849924/job/152976649972) | 2026-12-15T22:41:43Z | 2026-12-15T22:42:30Z | success | — |
| [68a9489](ci-49665849924.json) | [ubuntu-latest](https://github.com/perintyler/vepo/actions/runs/49665849924/job/152976650083) | 2026-12-15T22:41:43Z | 2026-12-15T22:43:22Z | cancelled | [467 PASS](tests-152976650083.jsonl) |
| [68a9489](ci-49665849924.json) | [macos-latest](https://github.com/perintyler/vepo/actions/runs/49665849924/job/152976650148) | 2026-12-15T22:41:44Z | 2026-12-15T22:43:32Z | cancelled | — |
| [68a9489](ci-49665849924.json) | [CI result](https://github.com/perintyler/vepo/actions/runs/49665849924/job/152977843847) | 2026-12-15T22:43:33Z | 2026-12-15T22:43:38Z | failure | — |
| [7fa39f1](ci-49665861713.json) | [Changed paths](https://github.com/perintyler/vepo/actions/runs/49665861713/job/152976613783) | 2026-12-15T22:41:40Z | 2026-12-15T22:41:44Z | success | — |
| [7fa39f1](ci-49665861713.json) | [macos-latest](https://github.com/perintyler/vepo/actions/runs/49665861713/job/152976682477) | 2026-12-15T22:41:47Z | 2026-12-15T22:43:23Z | success | [447 PASS](tests-152976682477.jsonl) |
| [7fa39f1](ci-49665861713.json) | [ubuntu-latest](https://github.com/perintyler/vepo/actions/runs/49665861713/job/152976682483) | 2026-12-15T22:41:46Z | 2026-12-15T22:44:11Z | success | [466 PASS, 8 ok](tests-152976682483.jsonl) |
| [7fa39f1](ci-49665861713.json) | [Linux Runtime Isolation (Postgres + Compose + OverlayFS)](https://github.com/perintyler/vepo/actions/runs/49665861713/job/152976682512) | 2026-12-15T22:41:46Z | 2026-12-15T22:42:39Z | success | — |
| [7fa39f1](ci-49665861713.json) | [CI result](https://github.com/perintyler/vepo/actions/runs/49665861713/job/152978251709) | 2026-12-15T22:44:12Z | 2026-12-15T22:44:17Z | success | — |
| [e196c7a](ci-49666153632.json) | [Changed paths](https://github.com/perintyler/vepo/actions/runs/49666153632/job/152977914047) | 2026-12-15T22:43:40Z | 2026-12-15T22:43:43Z | success | — |
| [e196c7a](ci-49666153632.json) | [Linux Runtime Isolation (Postgres + Compose + OverlayFS)](https://github.com/perintyler/vepo/actions/runs/49666153632/job/152977969248) | 2026-12-15T22:43:46Z | 2026-12-15T22:44:38Z | success | — |
| [e196c7a](ci-49666153632.json) | [ubuntu-latest](https://github.com/perintyler/vepo/actions/runs/49666153632/job/152977969300) | 2026-12-15T22:43:46Z | 2026-12-15T22:45:59Z | success | [468 PASS, 8 ok](tests-152977969300.jsonl) |
| [e196c7a](ci-49666153632.json) | [macos-latest](https://github.com/perintyler/vepo/actions/runs/49666153632/job/152977969385) | 2026-12-15T22:43:48Z | 2026-12-15T22:47:25Z | success | [449 PASS](tests-152977969385.jsonl) |
| [e196c7a](ci-49666153632.json) | [CI result](https://github.com/perintyler/vepo/actions/runs/49666153632/job/152980319523) | 2026-12-15T22:47:27Z | 2026-12-15T22:47:31Z | success | — |
| [45cfb7d](ci-49666500994.json) | [Changed paths](https://github.com/perintyler/vepo/actions/runs/49666500994/job/152978871227) | 2026-12-15T22:45:11Z | 2026-12-15T22:45:14Z | success | — |
| [45cfb7d](ci-49666500994.json) | [macos-latest](https://github.com/perintyler/vepo/actions/runs/49666500994/job/152978930917) | 2026-12-15T22:45:17Z | 2026-12-15T22:48:12Z | success | [451 PASS](tests-152978930917.jsonl) |
| [45cfb7d](ci-49666500994.json) | [ubuntu-latest](https://github.com/perintyler/vepo/actions/runs/49666500994/job/152978930924) | 2026-12-15T22:45:16Z | 2026-12-15T22:47:49Z | success | [470 PASS, 8 ok](tests-152978930924.jsonl) |
| [45cfb7d](ci-49666500994.json) | [Linux Runtime Isolation (Postgres + Compose + OverlayFS)](https://github.com/perintyler/vepo/actions/runs/49666500994/job/152978930953) | 2026-12-15T22:45:16Z | 2026-12-15T22:46:05Z | success | — |
| [45cfb7d](ci-49666500994.json) | [CI result](https://github.com/perintyler/vepo/actions/runs/49666500994/job/152980810148) | 2026-12-15T22:48:14Z | 2026-12-15T22:48:18Z | success | — |
| [dfdfe2f](ci-49666978389.json) | [Changed paths](https://github.com/perintyler/vepo/actions/runs/49666978389/job/152980561627) | 2026-12-15T22:47:51Z | 2026-12-15T22:47:55Z | success | — |
| [dfdfe2f](ci-49666978389.json) | [Linux Runtime Isolation (Postgres + Compose + OverlayFS)](https://github.com/perintyler/vepo/actions/runs/49666978389/job/152980632330) | 2026-12-15T22:47:57Z | 2026-12-15T22:48:52Z | success | — |
| [dfdfe2f](ci-49666978389.json) | [macos-latest](https://github.com/perintyler/vepo/actions/runs/49666978389/job/152980632366) | 2026-12-15T22:47:58Z | 2026-12-15T22:53:08Z | success | [451 PASS](tests-152980632366.jsonl) |
| [dfdfe2f](ci-49666978389.json) | [ubuntu-latest](https://github.com/perintyler/vepo/actions/runs/49666978389/job/152980632406) | 2026-12-15T22:47:57Z | 2026-12-15T22:50:09Z | success | [470 PASS, 8 ok](tests-152980632406.jsonl) |
| [dfdfe2f](ci-49666978389.json) | [CI result](https://github.com/perintyler/vepo/actions/runs/49666978389/job/152983947008) | 2026-12-15T22:53:10Z | 2026-12-15T22:53:16Z | success | — |
| [3c0df61](ci-49667419839.json) | [Changed paths](https://github.com/perintyler/vepo/actions/runs/49667419839/job/152982121062) | 2026-12-15T22:50:18Z | 2026-12-15T22:50:24Z | success | — |
| [3c0df61](ci-49667419839.json) | [Linux Runtime Isolation (Postgres + Compose + OverlayFS)](https://github.com/perintyler/vepo/actions/runs/49667419839/job/152982205959) | 2026-12-15T22:50:26Z | 2026-12-15T22:51:29Z | success | — |
| [3c0df61](ci-49667419839.json) | [macos-latest](https://github.com/perintyler/vepo/actions/runs/49667419839/job/152982205997) | 2026-12-15T22:50:27Z | 2026-12-15T22:56:00Z | success | [459 PASS](tests-152982205997.jsonl) |
| [3c0df61](ci-49667419839.json) | [ubuntu-latest](https://github.com/perintyler/vepo/actions/runs/49667419839/job/152982206033) | 2026-12-15T22:50:26Z | 2026-12-15T22:52:54Z | success | [478 PASS, 8 ok](tests-152982206033.jsonl) |
| [3c0df61](ci-49667419839.json) | [CI result](https://github.com/perintyler/vepo/actions/runs/49667419839/job/152985749965) | 2026-12-15T22:56:02Z | 2026-12-15T22:56:06Z | success | — |
| [3d6ccde](ci-49667666370.json) | [Changed paths](https://github.com/perintyler/vepo/actions/runs/49667666370/job/152982995935) | 2026-12-15T22:51:40Z | 2026-12-15T22:51:43Z | success | — |
| [3d6ccde](ci-49667666370.json) | [ubuntu-latest](https://github.com/perintyler/vepo/actions/runs/49667666370/job/152983047262) | 2026-12-15T22:51:45Z | 2026-12-15T22:54:11Z | failure | [477 PASS, 1 TRY 1 FAIL, 1 TRY 2 FAIL](tests-152983047262.jsonl) |
| [3d6ccde](ci-49667666370.json) | [macos-latest](https://github.com/perintyler/vepo/actions/runs/49667666370/job/152983047285) | 2026-12-15T22:51:45Z | 2026-12-15T22:54:22Z | failure | [458 PASS, 1 TRY 1 FAIL, 1 TRY 2 FAIL](tests-152983047285.jsonl) |
| [3d6ccde](ci-49667666370.json) | [Linux Runtime Isolation (Postgres + Compose + OverlayFS)](https://github.com/perintyler/vepo/actions/runs/49667666370/job/152983047301) | 2026-12-15T22:51:45Z | 2026-12-15T22:52:35Z | success | — |
| [3d6ccde](ci-49667666370.json) | [CI result](https://github.com/perintyler/vepo/actions/runs/49667666370/job/152984719127) | 2026-12-15T22:54:24Z | 2026-12-15T22:54:27Z | failure | — |
| [03135c1](ci-49668386987.json) | [Changed paths](https://github.com/perintyler/vepo/actions/runs/49668386987/job/152985573489) | 2026-12-15T22:55:45Z | 2026-12-15T22:55:51Z | success | — |
| [03135c1](ci-49668386987.json) | [Linux Runtime Isolation (Postgres + Compose + OverlayFS)](https://github.com/perintyler/vepo/actions/runs/49668386987/job/152985664573) | 2026-12-15T22:55:53Z | 2026-12-15T22:56:41Z | success | — |
| [03135c1](ci-49668386987.json) | [ubuntu-latest](https://github.com/perintyler/vepo/actions/runs/49668386987/job/152985664694) | 2026-12-15T22:55:54Z | 2026-12-15T22:58:24Z | success | [479 PASS, 8 ok](tests-152985664694.jsonl) |
| [03135c1](ci-49668386987.json) | [macos-latest](https://github.com/perintyler/vepo/actions/runs/49668386987/job/152985664739) | 2026-12-15T22:55:54Z | 2026-12-15T22:59:05Z | success | [460 PASS](tests-152985664739.jsonl) |
| [03135c1](ci-49668386987.json) | [CI result](https://github.com/perintyler/vepo/actions/runs/49668386987/job/152987650990) | 2026-12-15T22:59:08Z | 2026-12-15T22:59:17Z | success | — |
