# Testing a variance equalizer for future prices

Saved d8206f57212fea1cdbdf2c89e49644ceb815d502a3ac37c5547538556dc519df, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 9c5d6b1eb19df47e7ccb1314b2d7dc0eb12dbca4390fad57b501515ede33b881. The F503 upper values at even horizons suggest an increasing function of absolute margin for which stopping after a tie and continuing have the same net value. A motivation is the [folded normal](https://stat.cmu.edu/technometrics/59-69/VOL-03-04/v0304543.pdf) scaling of absolute margins. A centered Gaussian of variance r has absolute-value variance r(1−2/π). A discrete analogue may require a correction near zero.

For even h take f(0)=0 and recursively require Var f(|S_r|)=r at even r through h. If the two endpoints of probability q together have unknown value y and the other points contribute unnormalized moments a and b, the larger root is

    y=a/(1−q)+√((r−b+a²/(1−q))/(q(1−q))).

Whenever every shifted continuation with r steps left has variance ≥r too, the law of total variance bounds stopped conditional expectation variance by expected length. Normalize the full terminal function by subtracting its mean then dividing by its pair coefficient. This gives an upper information certificate via F503. If nonzero shifts have strict slack, a matching estimator must stop only at ties before the horizon and be proportional to that conditional expectation by equality in Cauchy–Schwarz.

The diagnostic solves for the only possible aggregate stopping masses from the largest terminal margin down. Given a stop after t on a tie of total probability w, the terminal signed-margin mass of these paths under hypothetical completion is w times the fair h−t step distribution. Replace their endpoint payoff by the mean of that shorter walk. Enforcing the target conditional projection at margin h fixes the scale. At margin h−2, only a stop after two can have contributed, and so on.

Python3.13.12 -B offline.py reproduces first.txt. Decimal precision 80, 1334016 charged terms including replay. All even h through 32 give real roots and positive tested nontie slack. At 16 the suggested information 8.55093329 lies inside F503. The primal probability slack first appears negative at h=24, about −0.00683. Thus the apparent exact rule needs a stronger check. Sol equalizer504 showed shifted variance control through shift three and refuted global discrete convexity of the recursive curve using the first three roots. Inference unknown. Next certify the probability obstruction rigorously.
