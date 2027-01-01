# What a labeled syntax receipt buys

On the controlled six-proposal panel the minimum worst-case target counts are two with labeled results, three with adaptive OR, and four with fixed OR under at most one independent defect. A target can span either group of three but cannot cross groups. Two groups require two named covers. Seven possible fault states require three binary replies. Test the first group. If positive, distinguish its three members with two more bits. Otherwise ask about two members of the other group, then resolve the pair or remaining singleton versus clean. Nonadaptively each group needs two bits for its three nonzero signatures. This corrects the original prediction of four adaptive targets, falsified by the planner and independently by Sol. Four unrestricted proposals require one labeled target or three binary targets, even adaptively.

The implementation runs every arm on the same native named Vepo syntax API. It projects verified receipts to OR in the scalar algorithm. The binary channel is simulated. Each probe is one syntax command for one immutable target. A multi-member probe also composes with conflict refusal, reads the fresh history entry, and validates every requested text and executable flag against individually read proposal inputs. No proposal code runs. All calls run serially. The model assumes regular UTF-8 text, trusted immutable CLI reads, path-local parse issues and a supplied hereditary legality relation. The digest is checked for format only. The task is file syntax observation, with no claim about other files or a mergeable release. The Director's unavailable-source syntax replay is separate.

## Matched totals

Each row covers clean and every singleton once. Reads include initial and target validation. Each composition also has one op log call. Files means requested parse labels, equal to verified labels here. Each syntax attempt gave one bound target. Total CLI calls in these rows equal reads + twice compositions + targets.

| Paths | Strategy | Reads | Compositions | Targets | Files | CLI calls |
|---|---|---:|---:|---:|---:|---:|
|6|Labeled cover|84|14|14|42|126|
|6|Adaptive OR|80|11|20|38|122|
|6|Fixed OR|98|28|28|56|182|
|4|Labeled cover|40|5|5|20|55|
|4|Adaptive OR|37|4|13|17|58|
|4|Fixed OR|45|10|15|25|80|

The cover used fewer targets and more file labels than adaptive OR. On six it even issued four more CLI calls. The cover certifies arbitrary fault counts while adaptive OR can infer untested labels after a positive. Under the same one-fault promise a labeled strategy can emulate OR, and can also stop after the first positive target. The comparison therefore establishes no intrinsic cost disadvantage of receiving extra information. These particular witnesses optimize target count, with arbitrary tie breaking on other costs. A multi-target API or a different cost model can change the result.

## Failures and controls

Across both panels 36 matched rows passed. Extra fault mask 9 produced 9 in both named panels and silently yielded 1 under adaptive OR on six, the same transcript as singleton 1. No multi-fault fixed control. Four planned abstentions were cross-group composition conflict, duplicate owned path, missing manifest input rejected at read, and changed source after composition. The first prototype mistook a valid parse-error exit 1 for dispatch failure. Recovered by requiring the exact target status, file issues and exit to agree. Separate synthetic tests cover partial, duplicate, malformed, wrong-target, mode-only and inconsistent responses. Four test methods passed. The changed-path configured check ran cargo fmt only. Direct native syntax passed on all four Python files.

A fresh Sol challenger caught the erroneous estimate and requested accounting and malformed input controls. Another Sol validator checked second.log independently. Its adapted script reproduces the same aggregate checks on final.log, including 101 probe events, OR prefix consistency and labels. Prefix consistency alone cannot establish what information a caller could see. Each complete run logged 742 child dispatches including fixture setup and controls, 739 Vepo and three Git. No wall-time, paid workload or parser reuse measurement. Per-agent inference costs unknown.

For comparison [group testing](https://arxiv.org/pdf/1902.06002) studies recovery from pooled observations and [Wagner and Graham](https://harmonia.cs.berkeley.edu/papers/twagner-parsing.pdf) study incremental parsing. Our contribution here is a small controlled realization of the change in observation granularity and its limits on saved revisions.

## Replay

Python 3.13.12. Base d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI and MCP 2bb27f6. Parent 97c36aa42d125d7e8c3ab77bf54601332c80f230a245ae2cb416b40c2a5beef0, saved d6014326d1db1835a2808908e8b09677007806c52e705b6463186d8a3de4e6c6. Four new paths under research/foundations with content and executable flags verified. In F10-native, check shasum -a 256 -c EVIDENCE.sha256, manifest SHA-256 a80c47fd1761372bcd0de32f0e7f658375cddf22702c9cfa9e7eaa43c5c7a6b1. Run from the assigned Slot root after verifying the saved paths. Redirect new logs to private scratch. Random ref names, IDs and temporary paths can vary. Use validate.py on a new log and compare the derived totals with validated-final.txt.

    python3.13 -B research/foundations/test_capacity.py -v
    python3.13 -B research/foundations/native_trial.py

Next measure how much agent selection can exploit exchange structure before any proposal is generated.
