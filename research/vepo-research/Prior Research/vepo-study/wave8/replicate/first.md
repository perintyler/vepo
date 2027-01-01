| File | Decision | Static review |
| --- | --- | --- |
| `t1_P.py` | Accept | A former child enters a longer ancestor cycle while ordinary children still count. Baseline subtraction, reset charges, and quiet-window expectations agree with the contract. |
| `t5_P.py` | Accept | Retains the earlier detached charge when a tracked PID becomes an ancestor and exercises first-detached counters below and equal to baseline. Quiet-window assertions model the reset as CPU work. |
| `t8_P.py` | Accept | Covers both cycle shapes and detachment after reattachment. The expected charges use the previous detached sample and count a first-detached zero below baseline correctly. |
| `t7_Q.py` | Accept | The huge integer preserves the intended flaky schedule. Late audit validation and the complete ledger with a numeric trial alias provide independent regression coverage. |
| `t9_Q.py` | Accept | Validates signed zero at the inclusive boundary, boolean-like flags whose values otherwise match, quorum batching, and ledger trial aliases in complete fixtures. |
| `t11_Q.py` | Accept | Uses a valid complete ledger as a control for missing and malformed trials. The extended flaky batch follows the schedule and preserves the majority verdict. |

All six suites use deterministic offline fixtures, public behavior, and constructs supported on CPython 3.11–3.14. Static review only.
