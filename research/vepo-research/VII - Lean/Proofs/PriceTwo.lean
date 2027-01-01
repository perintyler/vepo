import PriceSmall
namespace Occupancy
namespace Price
open Batch Envelope Envelope.Histogram
variable {X : Type} [DecidableEq X] {xs ys : List X}
  {k m : Nat} {f g : Row} {T : Int}

def triple (a b c : Nat) : Row := fun i =>
  if i=1 then a else if i=2 then b else if i=3 then c else 0

theorem validThree (a b c : Nat) : Valid 3 ↑(a+2*b+3*c) (triple a b c) := by
  constructor
  · intro i _; unfold triple;split <;> repeat' first | split | omega
  simp [mass,sum,triple]

theorem validTwo (a b : Nat) : Valid 2 ↑(a+2*b) (triple a b 0) := by
  constructor
  · intro i _; unfold triple;split <;> repeat' first | split | omega
  simp [mass,sum,triple]

theorem costThree {xs : List Nat} (v : Bounded xs 2) (h : xs.length=3) : cost xs=2 := by
  have := peakBound v 0
  have := room xs 0
  unfold cost Classes.packed FixedLoss.need
  split <;> omega

theorem two (m : Nat) : GraphConflict 2 m ↔ m=2 ∨ 4≤m := by
  rw [transfer]
  constructor
  · intro p
    have := before 0 m p
    by_cases h : m=3
    · obtain ⟨xs,ys,a,b,u,v,_,z⟩ := p
      exact False.elim (z ((costThree u (a.trans h)).trans (costThree v (b.trans h)).symm))
    omega
  intro p
  have w : Valid 1 m (triple m 0 0) := by
    constructor
    · intro i _;unfold triple;split <;> repeat' first | split | omega
    simp [mass,sum,triple]
  have r : Valid 2 m (triple (m%2) (m/2) 0) := by
    simpa only [Nat.mod_add_div] using validTwo (m%2) (m/2)
  obtain ⟨xs,a,u,t,d⟩ := decode w (by simp [triple];omega) (by decide)
  obtain ⟨ys,b,v,q,e⟩ := decode r (by simp [triple];omega) (by decide)
  refine ⟨xs,ys,a,b,(fun y l => Nat.le_trans (u y l) (by decide)),v,?_,?_⟩
  · intro i l
    have : i=0 ∨ i=1 := by omega
    rcases this with rfl|rfl
    · rw [t,q];simp [forecast,sum]
    rw [singleDraw,singleDraw,a,b]
  rw [d,e]
  simp [credit,half,sum,triple,Classes.packed,FixedLoss.need]
  split <;> repeat' first | split | omega

#print axioms two
end Price
end Occupancy
