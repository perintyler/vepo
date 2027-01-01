Sat Dec 19 13:07:17 UTC 2026
# Validation design
Exact restricted minimal supports for two blocks of size three. Exhaust all coordinate sets and their subsets to find representations, at most 3^6=729 feasibility checks per transcript. For 18 three-step random systems test every intermediate envelope on all 64 coordinate sets, select the density maximizer and extend by a sparsest representation, and verify the residual inequality at each S. Reserve 18*4*1100=79200 subset or feasibility checks plus 30000 additional lower bound checks, 70000 retry. Total 179200. Seed 68.
