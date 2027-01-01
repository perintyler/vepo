import MixGcd
namespace Envelope
namespace Mixture
open Cells Copies
variable {I : Nat → Prop} {H G A : Row} {j x n m p q B : Nat} {w : Word}
open Winners Guarded
variable {T U : Table} {ids ts : Word} {f : Query}

theorem zeroLaw (c : Correct f) (h : Valid H I T) (g : Valid G I U)
    (r : Listed I H ids ts) (e : Pure I H G) :
    stepSize f T U ids ts = 0 ↔ Rigid I H G := by
  rw [← Nat.zero_dvd,stepSize,aggregate]
  have z (x j) (u : Used I H x j) :
      0 ∣ diff ((T x j).getD 0) ((U x j).getD 0) ↔ dist H x j = dist G x j := by
    rw [h.costed _ (visible u) _ (reached u),
        g.costed _ (visible u) _ (reached ((invariant e).mp u)),Nat.zero_dvd,diff]
    omega
  simp only [gaps,List.forall_mem_flatMap,List.forall_mem_map,usedLaw c h r]
  constructor
  · intro t x j u
    obtain ⟨w,o,_,a⟩ := id u
    have y := r.covers _ o a.1 _ ((pick a.1).mp a).1
    exact (z x j u).mp (t j y x u)
  exact fun t _ _ _ u => (z _ _ u).mpr (t _ _ u)

theorem commonLaw (c : Correct f) (h : Valid H I T) (g : Valid G I U)
    (r : Listed I H ids ts) (u : Bound I H B) (v : Bound I G B)
    (t : Substitutable I H G) :
    (∃ A, Bound I A B ∧ Delay I H A ∧ Delay I G A ∧ Substitutable I H A) ↔
      stepSize f T U ids ts = 0 :=
  (share u v t).trans (zeroLaw c h g r ((Duel.history u v).mp t).2).symm

#print axioms commonLaw
end Mixture
end Envelope
