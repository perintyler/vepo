Sat Dec 19 15:02:53 UTC 2026
# Constructive grid
For n=256,1024,4096,16384 use posterior conditional on predicted anchor sign b and setup Y with Y_1=b. Let conditional error e=c_b/n and aim rare cosine X·Y/n = 0.99 min(cap,√((1−e)/c_b)), rounded down to feasible lattice. Correct branch mean from E[X_1 cosine]=b/(n−1). Fill remaining second moment via small symmetric bracket around correct mean. Check all pair, triple and quadruple hypergeometric profiles and both b for c_b=0,1/4,1,9/4,4,9,16 and e=1/4,1/2. Charge ≤140000 profile entries. Record failures.
