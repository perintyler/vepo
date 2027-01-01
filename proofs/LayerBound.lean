import LayerSign
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

theorem firstBound : avoid xs A F is≤hits xs A := by
  induction xs with
  | nil => exact Int.le_refl _
  | cons x xs ih =>
    unfold avoid at *
    rw [step,step x xs A]
    grind

theorem noIndex : truncation xs A F [] n=sign n (avoid xs A F []) := by
  unfold truncation
  induction n with
  | zero => simp [alternating,sign,avoid,zeroLayer]
  | succ n ih =>
    rw [alternating,ih,sign]
    simp [layer,picks]

theorem lower : sign n (avoid xs A F is)≤truncation xs A F is n := by
  induction is generalizing n A with
  | nil => exact Int.le_of_eq noIndex.symm
  | cons i is ih =>
    cases n with
    | zero =>
      rw [truncation,alternating,sign,zeroLayer]
      exact firstBound
    | succ n =>
      rw [dropIndex,signSub,addIndex]
      have l := ih (A:=A) (n:=n+1)
      have r := ih (A:=fun x => A x ∧ F i x) (n:=n)
      simp only [sign] at l ⊢
      omega

theorem bonferroni :
    0≤truncation xs A F is n-sign n (avoid xs A F is) ∧
    truncation xs A F is n-sign n (avoid xs A F is)≤layer xs A F is (n+1) := by
  have y := lower (xs:=xs) (A:=A) (F:=F) (is:=is) (n:=n+1)
  have z := lower (xs:=xs) (A:=A) (F:=F) (is:=is) (n:=n)
  unfold truncation at *
  rw [sign,alternating] at y
  omega

#print axioms bonferroni
end Layers
end EndTrim
