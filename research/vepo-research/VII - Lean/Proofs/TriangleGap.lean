import GapPrice
namespace Pins
namespace Trade

def tri := ring 3 1 (by decide)

theorem same (t r n : Nat) :
    Budget (List.replicate t tri) r n ↔ r ≤ t ∧ 6^r ≤ n := by
  induction t generalizing r n with
  | zero => rw [List.replicate_zero,emptyLaw]; cases r <;> simp <;> omega
  | succ t ih =>
    rw [List.replicate_succ,step,ih,ih]
    change (r ≤ t ∧ 6^r ≤ n) ∨ (r-1 ≤ t ∧ 6^(r-1) ≤ n/6) ↔ _
    cases r with
    | zero => simp; omega
    | succ r =>
      simp only [Nat.succ_sub_one,Nat.pow_succ]
      omega

theorem triGap (t d n : Nat) :
    Gap (List.replicate t tri) d n ↔ 6^(t-d/2) ≤ n := by
  have wt : weight (List.replicate t tri) = t := by
    induction t with
    | zero => rfl
    | succ t ih =>
      rw [List.replicate_succ]
      change 1 + weight (List.replicate t tri) = _
      omega
  rw [slack,wt,same]
  exact and_iff_right (Nat.sub_le _ _)

/-- For a quota of two, taking the cheapest cycle first wastes a factor six. -/
def panel := [ring 3 1 (by decide),ring 5 2 (by decide)]

theorem split : Gap panel 2 10 ∧ ¬Gap panel 2 9 ∧ ¬Gap panel 1 59 ∧ Gap panel 1 60 := by
  simp only [← decideGap]
  decide

#print axioms same
#print axioms triGap
#print axioms split
end Trade
end Pins
