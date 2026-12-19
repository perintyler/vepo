# Queue benchmark tables

3 rounds. Each number is the median (minimum–maximum). Tests and times include the independent audit in the total columns. Selected letters are proposed changes. No changes landed. Lost letters identify a verified strict superset another method found in the same trial.

## Seven deterministic Jinja batches per round

| Strategy | Total tests | Total seconds | Selected changes | Failed audits |
|---|---:|---:|---:|---:|
| Current queue | 70 (70–70) | 100.58 (100.47–100.76) | 43 (43–43) | 0 |
| Queue + rescue | 87 (87–87) | 151.43 (151.32–151.81) | 45 (45–45) | 0 |
| Git bisect | 52 (52–52) | 145.33 (144.86–145.42) | 43 (43–43) | 0 |
| Git drop | 55 (55–55) | 170.09 (168.62–170.68) | 45 (45–45) | 0 |

## All pass · 4

Input order `abcd`

| Strategy | Tests to select | Total tests | Selection s | Total s | Selected | Passed audits | Lost |
|---|---:|---:|---:|---:|---|---:|---|
| Current queue | 1 (1–1) | 2 (2–2) | 3.26 (3.26–3.35) | 6.48 (6.42–6.66) | abcd | 3/3 | — |
| Queue + rescue | 1 (1–1) | 2 (2–2) | 3.23 (3.22–3.33) | 6.45 (6.33–6.57) | abcd | 3/3 | — |
| Git bisect | 1 (1–1) | 2 (2–2) | 3.19 (3.14–3.28) | 6.38 (6.33–6.49) | abcd | 3/3 | — |
| Git drop | 1 (1–1) | 2 (2–2) | 3.22 (3.10–3.23) | 6.41 (6.26–6.46) | abcd | 3/3 | — |

## One bad change · 4

Input order `abXc`

| Strategy | Tests to select | Total tests | Selection s | Total s | Selected | Passed audits | Lost |
|---|---:|---:|---:|---:|---|---:|---|
| Current queue | 6 (6–6) | 7 (7–7) | 9.70 (9.67–10.46) | 12.80 (12.73–13.78) | abc | 3/3 | — |
| Queue + rescue | 7 (7–7) | 8 (8–8) | 13.57 (12.83–13.78) | 16.85 (15.90–17.06) | abc | 3/3 | — |
| Git bisect | 5 (5–5) | 6 (6–6) | 15.92 (15.82–16.48) | 19.05 (18.93–19.64) | abc | 3/3 | — |
| Git drop | 4 (4–4) | 5 (5–5) | 12.80 (12.67–13.16) | 15.93 (15.73–16.40) | abc | 3/3 | — |

## One bad change · 16

Input order `abcdefghijkXlmno`

| Strategy | Tests to select | Total tests | Selection s | Total s | Selected | Passed audits | Lost |
|---|---:|---:|---:|---:|---|---:|---|
| Current queue | 18 (18–18) | 19 (19–19) | 17.39 (16.85–17.40) | 20.56 (19.97–20.58) | abcdefghijklmno | 3/3 | — |
| Queue + rescue | 19 (19–19) | 20 (20–20) | 20.56 (20.11–20.71) | 23.77 (23.26–23.95) | abcdefghijklmno | 3/3 | — |
| Git bisect | 7 (7–7) | 8 (8–8) | 22.09 (22.01–22.67) | 25.23 (25.09–25.87) | abcdefghijklmno | 3/3 | — |
| Git drop | 13 (13–13) | 14 (14–14) | 42.56 (41.76–43.37) | 45.79 (44.84–46.57) | abcdefghijklmno | 3/3 | — |

## Two independent failures · 8

Input order `aXbcdYef`

| Strategy | Tests to select | Total tests | Selection s | Total s | Selected | Passed audits | Lost |
|---|---:|---:|---:|---:|---|---:|---|
| Current queue | 10 (10–10) | 11 (11–11) | 11.69 (11.63–12.07) | 14.78 (14.74–15.32) | abcdef | 3/3 | — |
| Queue + rescue | 19 (19–19) | 20 (20–20) | 41.37 (41.35–42.38) | 44.46 (44.43–45.51) | abcdef | 3/3 | — |
| Git bisect | 10 (10–10) | 11 (11–11) | 31.86 (31.64–32.00) | 35.00 (34.70–35.12) | abcdef | 3/3 | — |
| Git drop | 18 (18–18) | 19 (19–19) | 59.08 (58.04–59.15) | 62.30 (61.12–62.30) | abcdef | 3/3 | — |

## Incompatible pair · 8

Input order `abLcdeRf`

| Strategy | Tests to select | Total tests | Selection s | Total s | Selected | Passed audits | Lost |
|---|---:|---:|---:|---:|---|---:|---|
| Current queue | 13 (13–13) | 14 (14–14) | 17.67 (17.47–17.75) | 20.79 (20.53–20.87) | abLcdef | 3/3 | — |
| Queue + rescue | 14 (14–14) | 15 (15–15) | 18.87 (18.75–18.94) | 21.95 (21.80–21.96) | abLcdef | 3/3 | — |
| Git bisect | 6 (6–6) | 7 (7–7) | 15.31 (15.21–15.60) | 18.41 (18.35–18.76) | abLcdef | 3/3 | — |
| Git drop | 4 (4–4) | 5 (5–5) | 7.44 (7.35–7.48) | 10.49 (10.46–10.59) | abcdeRf | 3/3 | — |

## Split rename and independent failure · 4

Input order `PXCa`

| Strategy | Tests to select | Total tests | Selection s | Total s | Selected | Passed audits | Lost |
|---|---:|---:|---:|---:|---|---:|---|
| Current queue | 5 (5–5) | 6 (6–6) | 6.80 (6.75–6.89) | 9.96 (9.93–10.13) | a | 3/3 | PC |
| Queue + rescue | 9 (9–9) | 10 (10–10) | 16.77 (16.66–16.84) | 19.97 (19.79–19.98) | PCa | 3/3 | — |
| Git bisect | 10 (10–10) | 11 (11–11) | 15.05 (14.99–15.34) | 18.24 (18.17–18.58) | a | 3/3 | PC |
| Git drop | 3 (3–3) | 4 (4–4) | 6.80 (6.73–6.86) | 9.98 (9.87–10.09) | PCa | 3/3 | — |

## Misleading failure · 8

Input order `abcMdefg`

| Strategy | Tests to select | Total tests | Selection s | Total s | Selected | Passed audits | Lost |
|---|---:|---:|---:|---:|---|---:|---|
| Current queue | 10 (10–10) | 11 (11–11) | 11.81 (11.65–11.84) | 14.94 (14.78–15.03) | abcdefg | 3/3 | — |
| Queue + rescue | 11 (11–11) | 12 (12–12) | 14.91 (14.86–15.33) | 18.04 (17.99–18.56) | abcdefg | 3/3 | — |
| Git bisect | 6 (6–6) | 7 (7–7) | 19.28 (19.10–19.39) | 22.49 (22.25–22.55) | abcdefg | 3/3 | — |
| Git drop | 5 (5–5) | 6 (6–6) | 16.10 (16.02–16.17) | 19.28 (19.18–19.35) | abcdefg | 3/3 | — |

## Flaky test · 4

Input order `abcd`

| Strategy | Tests to select | Total tests | Selection s | Total s | Selected | Passed audits | Lost |
|---|---:|---:|---:|---:|---|---:|---|
| Current queue | 3 (3–3) | 6 (6–6) | 9.36 (9.08–9.41) | 18.68 (18.13–18.76) | abcd | 3/3 | — |
| Queue + rescue | 3 (3–3) | 6 (6–6) | 9.33 (9.11–9.41) | 18.63 (18.20–18.71) | abcd | 3/3 | — |
| Git bisect | 3 (3–3) | 6 (6–6) | 9.35 (9.04–9.43) | 18.62 (18.10–18.69) | abcd | 3/3 | — |
| Git drop | 3 (3–3) | 6 (6–6) | 9.18 (9.03–9.34) | 18.35 (18.02–18.56) | abcd | 3/3 | — |

## Six-change reference fixture

Input order `PCXYAB`

| Strategy | Tests to select | Total tests | Selection s | Total s | Selected | Passed audits | Lost |
|---|---:|---:|---:|---:|---|---:|---|
| Current queue | 8 (8–8) | 9 (9–9) | 0.33 (0.33–0.33) | 0.39 (0.38–0.39) | AB | 3/3 | PC |
| Queue + rescue | 26 (26–26) | 27 (27–27) | 2.00 (2.00–2.03) | 2.06 (2.05–2.09) | PCAB | 3/3 | — |
| Git bisect | 9 (9–9) | 10 (10–10) | 0.72 (0.71–0.72) | 0.77 (0.77–0.78) | PCAB | 3/3 | — |
| Git drop | 15 (15–15) | 16 (16–16) | 1.22 (1.21–1.23) | 1.27 (1.26–1.28) | PCAB | 3/3 | — |
