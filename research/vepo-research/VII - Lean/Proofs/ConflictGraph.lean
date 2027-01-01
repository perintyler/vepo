import CommonBudget
namespace Envelope
namespace Conflicts
open PairOracle FixedLoss
variable {Q R X I : Type} {m i j k n : Nat} {ps : List Pair} {xs ys : Word}
  {E : Nat → Nat → Prop} {D : Nat → Prop}

def edge (P : I → Nat → Prop) (F : I → Nat → X) (i j : Nat) :=
  ∃ a, P a i ∧ P a j ∧ F a i ≠ F a j

def Works (m : Nat) (f : Nat → Q → R) (P : I → Nat → Prop) (F : I → Nat → X)
    (qs : List Q) :=
  ∀ a, ∃ d : List (Option R) → X, ∀ i, Scalar.privateID m i → P a i →
    ∀ w, Seen (f i) qs w 1 → d w = F a i

def Work (m : Nat) (E : Nat → Nat → Prop) (xs : Word) (ps : List Pair) :=
  ∀ i ∈ xs, ∀ j ∈ xs, E i j → 2 ≤ gap (oracle m i) (oracle m j) ps

def Good (m : Nat) (f : Nat → Q → R) (E : Nat → Nat → Prop) (qs : List Q) :=
  ∀ i, Scalar.privateID m i → ∀ j, Scalar.privateID m j →
    E i j → 2 ≤ gap (f i) (f j) qs

theorem distance (P : I → Nat → Prop) (F : I → Nat → X)
    (m : Nat) (f : Nat → Q → R) (qs : List Q) :
    Works m f P F qs ↔ Good m f (edge P F) qs := by
  constructor
  · rintro h i v j u ⟨a,p,q,t⟩
    obtain ⟨d,b⟩ := h a
    apply Nat.lt_of_not_ge
    intro l
    obtain ⟨w,r,s⟩ := hide l
    exact t ((b i v p w r).symm.trans (b j u q w s))
  intro h a
  classical
  let live (w : List (Option R)) i := Scalar.privateID m i ∧ P a i ∧ Seen (f i) qs w 1
  refine ⟨fun w => if z : ∃ i, live w i then F a z.choose else F a 0,fun i p q w t => ?_⟩
  have z : ∃ i, live w i := ⟨i,p,q,t⟩
  obtain ⟨r,s,b⟩ := z.choose_spec
  simp only [dite_eq_left z]
  exact Classical.byContradiction fun u =>
    Nat.not_lt_of_ge (close b t) (h _ r i p ⟨a,s,q,u⟩)

theorem translated {S T : Type} (d : Adapter Q R S T)
    (f : Nat → Q → R) (g : Nat → S → T)
    (h : ∀ a ≤ m, ∀ q, d.recover q (g a (d.question q))=f a q)
    {qs : List Q} (z : Good m f E qs) :
    Good m g E (qs.map d.question) := by
  intro a u b v p
  refine Nat.le_trans (z a u b v p) ?_
  clear z
  induction qs with
  | nil => exact Nat.le_refl _
  | cons q qs ih =>
    rw [List.map_cons,gap,gap]
    have t : g a (d.question q)=g b (d.question q) → f a q=f b q := by
      intro e
      rw [← h a u.2 q,← h b v.2 q,e]
    grind


theorem transfer (P : I → Nat → Prop) (F : I → Nat → X) (m k : Nat) :
    (∃ qs, Works m (Target.observe m) P F qs ∧ qs.length≤k) ↔
    ∃ ps, Work m (edge P F) (PrivateQuery.labels m) ps ∧ ps.length≤k := by
  have link (ps) : Work m (edge P F) (PrivateQuery.labels m) ps ↔
      Good m (oracle m) (edge P F) ps := by
    simp only [Work,Good,PrivateQuery.listed,Scalar.privateID]
  constructor
  · rintro ⟨qs,h,b⟩
    have y := translated (simpler m) _ _ (fun _ u => reduce u) ((distance _ _ _ _ _).mp h)
    exact ⟨_,(link _).mpr y,by simpa using b⟩
  rintro ⟨ps,h,b⟩
  have y := translated (richer m) _ _ (fun a _ => produce m a) ((link _).mp h)
  exact ⟨_,(distance _ _ _ _ _).mpr y,by simpa using b⟩

#print axioms transfer
end Conflicts
end Envelope
