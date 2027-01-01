import ConflictMatch
namespace Envelope
namespace Conflicts
namespace Matching
open PairOracle FixedLoss
variable {Q R X I : Type} {m i j k n : Nat} {ps : List Pair} {xs ys : Word}
  {E : Nat → Nat → Prop} {D : Nat → Prop}
open Classes (delete rest)

theorem extract (p : Plan E D xs n) (d : xs.Nodup) :
    ∃ a, Pairs E D xs a ∧ price xs.length (forced D xs) a ≤ n := by
  induction p with
  | @stop xs b h =>
    have y : xs.filter (flag D) ⊆ xs.filter (fun i => !b i) := by
      intro i t
      simp [flag] at t
      simp [t.1,h i t.1 t.2]
    have z := List.Nodup.length_le_of_subset (d.filter _) y
    have := sizes xs b
    refine ⟨0,.stop,?_⟩
    unfold price forced width
    split <;> split <;> omega
  | step x y z a b c t _ ih =>
    obtain ⟨q,p,l⟩ := ih ((d.erase _).erase _)
    refine ⟨_,.step x y z a b c t p,?_⟩
    rw [fixed d x y z a b] at l
    have := Classes.length d x y z
    unfold price at *
    split <;> omega

theorem choose (d : xs.Nodup) (D : Nat → Prop) (k : Nat) :
    ∃ b : Nat → Bool, (∀ i∈xs, D i → b i=false) ∧
      (xs.filter b).length=min k (xs.length-forced D xs) := by
  let ys := xs.filter (fun i => !flag D i)
  let zs := ys.take k
  let b := fun i => decide (i∈zs)
  have a : zs ⊆ ys := (List.take_sublist _ _).subset
  have c : ys ⊆ xs := List.filter_sublist.subset
  refine ⟨b,?_,?_⟩
  · intro i _ h
    have u : i∉zs := by
      intro t
      have l := a t
      simp [ys,flag,h] at l
    simp [b,u]
  have e : (xs.filter b).Perm zs := by
    apply (List.perm_ext_iff_of_nodup (d.filter _)
      (List.Nodup.sublist (List.take_sublist _ _) (d.filter _))).mpr
    intro i
    simp [b]
    exact ⟨And.right,fun t => ⟨c (a t),t⟩⟩
  have v : forced D xs + ys.length = xs.length := sizes xs (flag D)
  rw [e.length_eq,List.length_take]
  omega

theorem finish (d : xs.Nodup) (E : Nat → Nat → Prop)
    (u : xs.length + forced D xs ≤ 2*k)
    (v : 2*xs.length≤3*k) (w : 0<forced D xs → 2≤k) :
    ∃ l, Plan E D xs l ∧ l≤k := by
  obtain ⟨b,h,g⟩ := choose d D k
  have := sizes xs b
  refine ⟨_,.stop b h,?_⟩
  unfold width
  split <;> omega

#print axioms extract
#print axioms finish
end Matching
end Conflicts
end Envelope
