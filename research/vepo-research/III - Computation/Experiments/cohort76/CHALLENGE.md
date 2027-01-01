# Independent challenge to the coupled-stream rank formula

UTC 2026-12-19T14:43:13Z. Inference cost unknown. Paper proof and counterexamples.

## Exact formula on the reachable domains

Let \(V_i\) be the binary assignment space for output \(i\), \(p_i\) the coordinate projection, and \(b_i\) the fixed initial assignment. Let \(W\leq \bigoplus_i V_i\) be the span of the allowed event masks, so that every \(w\in W\) is reachable and every \(t\in W\) can serve as a common continuation. Write \(U_i=p_i(W)\), let \(f_i\) denote the local output, and define

\[
K_i=\{u\in U_i : f_i(b_i+x+u)=f_i(b_i+x)\text{ for every }x\in U_i\}.
\]

Each \(K_i\) is a subspace, since composing two preserving translations gives another preserving translation. Let \(L:W\to\bigoplus_i U_i/K_i\) send \(w\) to \((p_i(w)+K_i)_i\).

If \(L(w)=L(w')\), every common continuation produces identical output vectors by the definition of the \(K_i\). If \(L(w)\ne L(w')\), choose a coordinate \(i\) where \(u=p_i(w'-w)\notin K_i\). Some \(x\in U_i\) witnesses unequal labels at \(b_i+x\) and \(b_i+x+u\). By the definition of \(U_i\), there is \(t\in W\) with \(p_i(t)=x-p_i(w)\). A common continuation with net mask \(t\) therefore distinguishes the two endpoints in coordinate \(i\). This lift needs only the projection to the distinguishing coordinate.

Every distinct \(L(w)\) thus requires a distinct persistent state even for a history-dependent implementation. Conversely storing \(L(w)\) and adding the encoded event suffices. The report is a well-defined function of this state, obtained from any representative in \(W\). The exact minimum is \(2^{\operatorname{rank}L}\) states or \(\operatorname{rank}L\) mutable bits, with fixed setup and unrestricted report computation. This argument also applies to endpoints whose current labels coincide. For example, \(f(x,y)=xy\) assigns the same current output to \(00\) and \(01\), but the common toggle of the first bit distinguishes them.

If \(U_i=V_i\), \(K_i\) is the global translation stabilizer and the planned formula follows. For arbitrary images, \(U_i\cap H_i\subseteq K_i\), where \(H_i\) is the global stabilizer. Equality can depend on the initial affine slice. Using the global quotients in the non-surjective case always gives an upper bound, and the bound can be strict.

## Independent outputs and coupled state

Take two copies of \(\mathbb F_2^3\) with a diagonal stream and zero initial assignments. Let \(f_1\) and \(f_2\) be the indicators of \(\{000,001,010\}\) and \(\{000,011,100\}\), respectively. Each set has odd size and therefore has trivial translation stabilizer, since any nonzero translation has two-element orbits. Every joint Boolean answer occurs. Both marginal assignment spaces are fully reachable. Yet the simultaneous quotient has rank three, versus six bits for independent event streams on the two copies. Even joint realizability of every answer tuple does not imply additivity of state costs.

## A single additional generator can erase arbitrarily large savings

Take one \(n\)-bit output space, a hyperplane \(U\), initial assignment zero, and the indicator of one point \(a\notin U\). With \(W=U\) the output is constant and needs zero bits. Its global stabilizer is trivial, so using the global quotient would predict \(n-1\) bits. Adding the one generator \(a\) makes the reachable space all of \(\mathbb F_2^n\), and the exact cost becomes \(n\) bits. In fact the same restricted domain direction \(U\) started from \(a\) already requires \(n-1\) bits because the reachable slice then contains the unique positive point. This separates the effect of enlarging the event span from the dependence on the fixed base.
