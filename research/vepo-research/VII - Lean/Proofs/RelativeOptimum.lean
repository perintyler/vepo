import RelativePair
namespace Envelope
namespace Hyperedge
open FixedLoss PairOracle
variable {Q R X : Type} {f : Nat → Q → R} {A : Nat → X → Prop}
  {S T : Nat → Prop} {m e k i j : Nat} {ps : List Pair} {xs : Word}

open Conflicts

theorem restrict (p : Compatible A T) (h : ∀ i, S i → T i) : Compatible A S := by
  obtain ⟨x,g⟩ := p
  exact ⟨x,fun i u => g i (h i u)⟩

theorem sufficient (h : Feasible m A k) :
    ∃ ps, Criterion m A (oracle m) ps 1 ∧ ps.length≤k := by
  obtain ⟨r,xs,d,s,z,n,t,l⟩ := h
  obtain ⟨ps,⟨c,w,g⟩,u⟩ := build t d s (fun _ h => h.1 rfl)
  refine ⟨ps,?_,Nat.le_trans u l⟩
  intro S p b
  by_cases a : ∃ i, S i ∧ i∈xs
  · obtain ⟨i,h,v⟩ := a
    by_cases y : ∃ j, S j ∧ j≠i
    · obtain ⟨j,q,e⟩ := y
      have f := b
      rw [exactly p ⟨i,h,j,q,Ne.symm e⟩] at f
      by_cases o : ∃ j, S j ∧ j∈xs ∧ i≠j
      · obtain ⟨j,a,t,e⟩ := o
        have l : Compatible A (extend m xs i j) := by
          apply Classical.byContradiction
          intro k
          have := w i v j t ⟨e,k⟩
          have := compare h a (oracle m) ps
          omega
        apply restrict l
        intro x m'
        by_cases n : x∈xs
        · exact .inr (few f c h v a t e x m' n)
        exact .inl ⟨p x m',n⟩
      have h1 : Compatible A (extend m xs i i) := by
        apply Classical.byContradiction
        intro b
        have := g i v b
        have := inside h ps
        omega
      apply restrict h1
      intro x m'
      by_cases n : x∈xs
      · exact .inr (.inl (by grind))
      exact .inl ⟨p x m',n⟩
    obtain ⟨y',t⟩ := r i (p i h)
    exact ⟨y',fun j a => (show j=i by grind) ▸ t⟩
  exact restrict z (fun i q => ⟨p i q,fun t => a ⟨i,q,t⟩⟩)

theorem optimum (m k : Nat) (A : Nat → X → Prop) :
    (∃ qs, Valid m A (Target.observe m) qs 1 ∧ qs.length≤k) ↔ Feasible m A k := by
  rw [transfer]
  exact ⟨fun ⟨_,p,q⟩ => necessary p q,sufficient⟩

#print axioms optimum
end Hyperedge
end Envelope
