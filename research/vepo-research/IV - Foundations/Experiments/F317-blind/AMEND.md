Sun Dec 20 04:09:41 UTC 2026
First run failed the size−rank(A) check at n=2 (reserve ≤500). The Gaussian elimination iterator enumerate(v) still referenced the pre-elimination object after rebinding v. Read each current pivot by index instead. A had two identical rows and an independent row at n=2. No observable changed.
