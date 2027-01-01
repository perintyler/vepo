import BudgetFloor
namespace Cache
namespace BudgetOrder
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

def singleton (k : Bool) : Moves Unit Bool Unit :=
  fun _ e _ => e=(.ok k,true)

def unchecked (_ : Unit) := False

theorem single {d : Cap Bool} {k : Bool} :
    Can (singleton k) unchecked d ↔ 1 ≤ d.entries ∧ d.weight k ≤ d.bytes := by
  constructor
  · rintro ⟨u,h⟩
    have z : k ∈ u () := (h.2.2 () (.ok k,true) () rfl).1
    have x : Fits d [k] :=
      shrink (h.2.1 ()) (by simp) (by simpa using z)
    simpa [Fits] using x
  rintro ⟨a,b⟩
  refine ⟨fun _ => [k],fun _ v => False.elim v,fun _ => by simp [Fits,a,b],?_⟩
  rintro _ e _ (rfl : e=(.ok k,true))
  simp [Hit,Allowed]

theorem sharp {m b : Nat} (z : b≤m) :
    Bounded m b (singleton false) unchecked (singleton true) unchecked ∧
    ¬Transfers (singleton false) unchecked (singleton true) unchecked := by
  constructor
  · intro d low high a
    exact single.mpr ⟨(single.mp a).1,Nat.le_trans (high true) (Nat.le_trans z low)⟩
  intro h
  let d : Cap Bool := ⟨1,m,fun k => if k then m+1 else 0⟩
  have r := h d (single.mpr (by simp [d]))
  have l := (single.mp r).2
  simp [d] at l
  omega

#print axioms single
#print axioms sharp
end BudgetOrder
end Cache
