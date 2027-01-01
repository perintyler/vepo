import SpreadAttain
namespace Occupancy
namespace Spread
open Batch Price Envelope Envelope.Histogram
variable {n k m t r : Nat} {f g : Row}

def Safe (k m d : Nat) :=
  ∀ F G : Nat → Nat, Bounded (outputs m F) k → Bounded (outputs m G) k →
    (∀ i<k, occupancy (outputs m F) i=occupancy (outputs m G) i) →
    ∀ q, Price.Fits m F q → Price.Fits m G (q+d)

theorem optimum (n m d : Nat) : Safe (n+4) m d ↔ width n m ≤ d := by
  simp only [Safe,Price.Fits,Histogram.optimum]
  constructor
  · intro h
    obtain ⟨xs,ys,a,b,p,q,s,r⟩ := attain n m
    obtain ⟨F,f⟩ := tabulate xs 0
    obtain ⟨G,g⟩ := tabulate ys 0
    rw [a] at f
    rw [b] at g
    specialize h F G
    rw [f,g] at h
    have := h p q s _ (Nat.le_refl _)
    omega
  intro h F G p q s l b
  have := upper (m:=m) p q (by simp [outputs,PrivateQuery.labels])
    (by simp [outputs,PrivateQuery.labels]) s
  omega

theorem examples : width 0 16=2 ∧ width 0 17=1 ∧ width 0 18=2 ∧
    width 1 40=3 ∧ width 1 41=3 := by decide

#print axioms optimum
#print axioms examples
end Spread
end Occupancy
