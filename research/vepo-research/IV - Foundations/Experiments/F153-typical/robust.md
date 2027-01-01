Sat Dec 19 18:31:39 UTC 2026
# Two candidate lower bounds
Single guard postorder layout in F152 delays root by both subtree completion durations if left root zero, by left only if one. Expected designated-exit time ≥(3/2)^h and H=O(h²). For multiple guards add k(h)=O(log h) unary jobs on entry and after left child of the two-barrier layout. Use one width-two guard per unary bit, blocking a boundary while previous job unknown if at least one of these k bits is zero. Need conflict conditions to control H. Predict linear average delay with H=O(log n loglog n) or better.
