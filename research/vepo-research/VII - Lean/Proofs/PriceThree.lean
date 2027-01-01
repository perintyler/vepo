import PriceBetween
namespace Occupancy
namespace Price
open Batch Envelope Envelope.Histogram
variable {X : Type} [DecidableEq X] {xs ys : List X}
  {k m : Nat} {f g : Row} {T : Int}

theorem exchange (m i j : Nat) :
    forecast 2 m (triple i (j+3) 0) 2=forecast 3 m (triple (i+3) j 1) 2 := by
  simp [forecast,sum,triple,Int.pow_succ]
  grind

theorem threeWitness (m i j : Nat) (h : 8≤m) (e : m=i+2*j+6) (v : i≤1) :
    Conflict 3 m := by
  have a : Valid 2 m (triple i (j+3) 0) := by
    rw [show m=i+2*(j+3) by omega];exact validTwo _ _
  have b : Valid 3 m (triple (i+3) j 1) := by
    rw [show m=i+3+2*j+3*1 by omega];exact validThree _ _ _
  obtain ⟨xs,l,u,t,d⟩ := decode a (by simp [triple];omega) (by decide)
  obtain ⟨ys,r,w,q,f⟩ := decode b (by simp [triple]) (by decide)
  refine ⟨xs,ys,l,r,(fun y z => Nat.le_trans (u y z) (by decide)),w,?_,?_⟩
  · intro n p
    have : n=0 ∨ n=1 ∨ n=2 := by omega
    rcases this with rfl|rfl|rfl
    · rw [t,q];simp [forecast,sum]
    · rw [singleDraw,singleDraw,l,r]
    rw [t,q,exchange]
  rw [d,f]
  simp [credit,half,sum,triple,Classes.packed,FixedLoss.need]
  split <;> repeat' first | split | omega

theorem three (m : Nat) : GraphConflict 3 m ↔ 8≤m := by
  rw [transfer]
  constructor
  · intro p
    have := before 1 m p
    by_cases l : 8≤m
    · exact l
    obtain ⟨xs,ys,a,b,u,v,t,z⟩ := p
    exact False.elim (z (between a b u v (by omega) (by omega) t))
  intro h
  exact threeWitness m (m%2) (m/2-3) h (by omega) (by omega)

theorem trivialBound (k m : Nat) (v : k≤1) : ¬GraphConflict k m := by
  rw [transfer]
  rintro ⟨xs,ys,a,b,h,g,_,z⟩
  have u : Bounded xs 1 := fun y l => Nat.le_trans (h y l) v
  have w : Bounded ys 1 := fun y l => Nat.le_trans (g y l) v
  have f := valid u
  rw [a,← b] at f
  exact z (stable u w (by omega) 0 (singleton f (valid w)))

#print axioms three
#print axioms trivialBound
end Price
end Occupancy
