import WindowEmpty
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n : Nat}

theorem firstEmpty (h : ∀ x∈xs, A x → ∀ i∈is, ¬F i x) :
    layer xs A F is 1=0 := by
  induction is with
  | nil => simp [layer,picks]
  | cons i is ih =>
    rw [push,zeroLayer,ih (fun x u p j m => h x u p j (List.mem_cons_of_mem i m)),
      Int.zero_add,hitZero]
    exact fun x u z => h x u z.1 i List.mem_cons_self z.2

theorem sharp :
    truncation xs A F is n=sign n (avoid xs A F is) ↔ layer xs A F is (n+1)=0 := by
  constructor
  · intro t
    induction is generalizing n A with
    | nil => simp [layer,picks]
    | cons i is ih =>
      cases n with
      | zero =>
        rw [truncation,alternating,zeroLayer,sign] at t
        exact firstEmpty (exactBase t)
      | succ n =>
        have l := lower (xs:=xs) (A:=A) (F:=F) (is:=is) (n:=n+1)
        have r := lower (xs:=xs) (A:=fun x => A x ∧ F i x) (F:=F) (is:=is) (n:=n)
        rw [addIndex,dropIndex,signSub,sign,sign] at t
        rw [sign] at l
        rw [push]
        have u := ih (n:=n+1) (A:=A) (by rw [sign];omega)
        have v := ih (n:=n) (A:=fun x => A x ∧ F i x) (by omega)
        omega
  intro z
  have := bonferroni (xs:=xs) (A:=A) (F:=F) (is:=is) (n:=n)
  omega

#print axioms sharp
end Layers
end EndTrim
