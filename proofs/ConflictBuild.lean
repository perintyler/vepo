import ConflictPack
namespace Envelope
namespace Conflicts
open PairOracle FixedLoss
variable {Q R X I : Type} {m i j k n : Nat} {ps : List Pair} {xs ys : Word}
  {E : Nat → Nat → Prop} {D : Nat → Prop}

open Classes (Inside delete rest)
theorem build (p : Plan E D xs k) (d : xs.Nodup) (s : Inside m xs)
    (ir : ∀ i, ¬ E i i) :
    ∃ ps, Live m E D xs ps ∧ ps.length≤k := by
  induction p with
  | @stop xs b h =>
    have a : Inside m (xs.filter b ++ xs.filter (fun i => !b i)) := by
      intro i t
      simp at t
      exact s _ (by grind)
    have r : xs ⊆ (xs.filter b ++ xs.filter (fun i => !b i)) := by
      intro i u;cases e : b i <;> simp [u,e]
    obtain ⟨ps,⟨g,c⟩,t⟩ := block _ _ a
    refine ⟨ps,⟨fun i u => g.1 _ (r u),?_,?_⟩,t⟩
    · intro i u j v e
      exact g.2 _ (r u) _ (r v) (by intro z;subst j;exact ir i e)
    intro i u v
    exact c i (by simp [h i u v,u])
  | @step xs i j n x y z a b c t _ ih =>
    have r : Inside m (delete xs i j) := fun _ v => s _ ((rest d).mp v).2.2
    obtain ⟨ps,⟨g,u,v⟩,l⟩ := ih ((d.erase i).erase j) r
    have w (k) (p : k ∈ xs) : k=i ∨ k=j ∨ k ∈ delete xs i j := by
      rw [rest d];grind
    refine ⟨(i,j)::ps,⟨?_,?_,?_⟩,by simp;omega⟩
    · intro k p
      rw [hits]
      rcases w _ p with rfl|rfl|q <;> first | simp | skip
      have := g _ q
      omega
    · intro k p o q e
      have ne : k≠o := by intro h;subst o;exact ir k e
      by_cases f : k ∈ delete xs i j
      · by_cases h : o ∈ delete xs i j
        · have := u k f o h e
          rw [gap];omega
        have l := Nat.le_trans (g k f) (upper (j:=o) ps (s _ p) ne)
        have y := w _ q
        have r := upper (j:=k) [(i,j)] (s _ q) (Ne.symm ne)
        rw [gapSymm,gap,gap] at r
        simp only [hits] at r
        rw [gap]
        grind
      have h : o ∈ delete xs i j := by
        rw [rest d] at f ⊢;grind
      have l := Nat.le_trans (g o h) (upper (j:=k) ps (s _ q) (Ne.symm ne))
      have y := w _ p
      have r := upper (j:=o) [(i,j)] (s _ p) ne
      rw [gapSymm,gap,gap] at r
      simp only [hits] at r
      rw [gapSymm,gap]
      grind
    intro k p h
    have f : k ∈ delete xs i j := by rw [rest d];grind
    have := v k f h
    rw [hits];omega

#print axioms build
end Conflicts
end Envelope
