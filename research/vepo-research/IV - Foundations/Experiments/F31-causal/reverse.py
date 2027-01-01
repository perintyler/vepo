from fractions import Fraction as F
early_failure_lower=F(2,3)**20
late_failure_upper=10*F(3,5)**21
assert late_failure_upper<early_failure_lower
print("early failure >=",early_failure_lower,"late failure <=",late_failure_upper)
