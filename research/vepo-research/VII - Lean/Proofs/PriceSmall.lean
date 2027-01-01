import PriceBoundary
namespace Occupancy
namespace Price
open Batch Envelope Envelope.Histogram
variable {X : Type} [DecidableEq X] {xs ys : List X}
  {k m : Nat} {f g : Row} {T : Int}

theorem hit (h : Bounded xs k) (x : X) (u : 0 < profile xs k) : peak xs=k := by
  have := peakBound h x
  apply Nat.le_antisymm this
  apply Nat.le_of_not_gt
  intro t
  unfold profile bucket at u
  rw [addExt (g:=fun _ => 0) (fun y _ => by
    have l := (frequent xs x).choose_spec.2 y
    simp [show xs.count y≠k by omega]),constant,Int.mul_zero] at u
  omega

theorem paid {xs : List Nat} (h : Bounded xs k) :
    cost xs = min (FixedLoss.need (xs.length-peak xs) 2)
      (Classes.packed xs.length (credit k (profile xs)).toNat) := by
  rw [balance h,Int.toNat_natCast];rfl

theorem before (k m : Nat) (h : Conflict (k+2) m) : (k+2)*2^k≤m := by
  apply (cutoff k m).mp
  obtain ⟨xs,ys,a,b,u,v,r,t⟩ := h
  refine ⟨xs,ys,a,b,u,v,r,fun p => t (stable u v (by omega) 0 ?_)⟩
  apply (tableLaw u v (by omega)).mp
  intro i l
  rcases Nat.eq_or_lt_of_le l with rfl|q
  · exact p
  exact r i q

theorem decode {f : Row} (a : Valid k m f) (u : 0 < f k) (b : 0<k) :
    ∃ xs : List Nat, xs.length=m ∧ Bounded xs k ∧
      (∀ j, occupancy xs j=forecast k m f j) ∧
      cost xs=min (FixedLoss.need (m-k) 2) (Classes.packed m (credit k f).toNat) := by
  obtain ⟨xs,h,l⟩ := realize a.1
  have z := sameForecast l m 1
  rw [one,one,(valid h).2,a.2] at z
  have r : xs.length=m := by omega
  refine ⟨xs,r,h,fun j => ?_,?_⟩
  · rw [← matchesDraws h,r,sameForecast l]
  rw [paid h,r,hit h 0 (by rw [l k b (Nat.le_refl _)];exact u),equalCredit l]

#print axioms decode
end Price
end Occupancy
