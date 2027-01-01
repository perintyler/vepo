import PriceTwo
namespace Occupancy
namespace Price
open Batch Envelope Envelope.Histogram
variable {X : Type} [DecidableEq X] {xs ys : List X}
  {k m : Nat} {f g : Row} {T : Int}

theorem limits {xs : List Nat} (h : Bounded xs 3) :
    0≤profile xs 1 ∧ 0≤profile xs 2 ∧ 0≤profile xs 3 ∧
    profile xs 1+2*profile xs 2+3*profile xs 3=xs.length ∧
    credit 3 (profile xs)=profile xs 2+profile xs 3 := by
  have z := valid h
  refine ⟨z.1 1 (by decide),z.1 2 (by decide),z.1 3 (by decide),?_,?_⟩
  · simpa [mass,sum] using z.2
  simp [credit,sum,half]

theorem smallCost {xs : List Nat} (h : Bounded xs 3)
    (l : 6≤xs.length) (u : xs.length≤7)
    (s : credit 3 (profile xs)=3 ∨ (credit 3 (profile xs)=1 ∧ 0<profile xs 3)) :
    cost xs = xs.length-3 := by
  have := peakBound h 0
  rw [paid h]
  unfold Classes.packed FixedLoss.need
  rcases s with p|⟨p,q⟩
  · rw [p];split <;> omega
  rw [hit h 0 q,p]
  split <;> omega

theorem between {xs ys : List Nat} (a : xs.length=m) (b : ys.length=m)
    (h : Bounded xs 3) (g : Bounded ys 3) (l : 6≤m) (u : m≤7)
    (p : ∀ i<3, occupancy xs i=occupancy ys i) : cost xs=cost ys := by
  have z : Match 3 m (profile xs) (profile ys) 2 := by
    intro i r
    have v := matchesDraws h i
    have w := matchesDraws g i
    rw [a] at v
    rw [b] at w
    rw [v,w,p i (by omega)]
  by_cases s : distinct 3 (profile xs)=distinct 3 (profile ys)
  · exact stable h g (a.trans b.symm) 0 (withSize z s)
  have r := ambiguity z 2 (by decide) (by decide)
  have t := ambiguity z 3 (by decide) (by decide)
  rw [show alt 3 2=3 by decide] at r
  rw [show alt 3 3= -1 by decide] at t
  obtain ⟨_,_,_,_,_⟩ := limits h
  obtain ⟨_,_,_,_,_⟩ := limits g
  simp only [Int.mul_neg,Int.mul_one] at t
  rw [show 2+1=3 by rfl] at t r
  have neq : profile xs 3 ≠ profile ys 3 := by omega
  have ax : profile xs 2 = 3 ∨ profile ys 2 = 3 := by omega
  have cx : credit 3 (profile xs)=3 ∨ (credit 3 (profile xs)=1 ∧ 0<profile xs 3) := by omega
  have cy : credit 3 (profile ys)=3 ∨ (credit 3 (profile ys)=1 ∧ 0<profile ys 3) := by omega
  rw [smallCost h (by omega) (by omega) cx,smallCost g (by omega) (by omega) cy,a,b]

#print axioms between
end Price
end Occupancy
