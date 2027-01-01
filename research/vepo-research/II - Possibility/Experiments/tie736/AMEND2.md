2026-12-20T23:56:38Z
Independent review of code after first source run identified an untested counter branch for k=0 and more than 250 variables. Explicitly emit units for that case. Observed maximum live payments 164, so no recorded source case reached it. Verify by output equality under final version.
