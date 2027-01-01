import HyperedgeCount
namespace Envelope
namespace Hyperedge
open FixedLoss PairOracle
variable {Q R X : Type} {f : Nat → Q → R} {A : Nat → X → Prop}
  {S T : Nat → Prop} {m e k i j : Nat} {ps : List Pair} {xs : Word}

theorem exact (m : Nat) (A : Nat → X → Prop) (f : Nat → Q → R) (qs : List Q) (e : Nat) :
    Valid m A f qs e ↔ Criterion m A f qs e := by
  constructor
  · rintro ⟨d,b⟩ S p h
    obtain ⟨w,t⟩ := conceal h
    exact ⟨d w,fun i u => b i (p i u) w (t i u)⟩
  intro h
  let cell := fun w i => Scalar.privateID m i ∧ Seen (f i) qs w e
  have a (w) : Compatible A (cell w) :=
    h _ (fun _ p => p.1) (bound (fun _ p => p.2))
  exact ⟨fun w => (a w).choose,fun _ p w g => (a w).choose_spec _ ⟨p,g⟩⟩

theorem translate {U V : Type} (d : Adapter Q R U V)
    (f : Nat → Q → R) (g : Nat → U → V)
    (h : ∀ a ≤ m, ∀ q, d.recover q (g a (d.question q))=f a q)
    {qs : List Q} (z : Criterion m A f qs e) :
    Criterion m A g (qs.map d.question) e := by
  intro S p t
  apply z S p
  apply Nat.le_trans _ t
  clear z t
  induction qs with
  | nil => exact Nat.le_refl _
  | cons q qs ih =>
    have w : Constant g S (d.question q) → Constant f S q := by
      intro v i a j b
      rw [← h i (p _ a).2,← h j (p _ b).2,v i a j b]
    rw [List.map_cons,count,count]
    split <;> split <;> grind

theorem transfer (m e k : Nat) (A : Nat → X → Prop) :
    (∃ qs, Valid m A (Target.observe m) qs e ∧ qs.length≤k) ↔
    ∃ ps, Criterion m A (oracle m) ps e ∧ ps.length≤k := by
  constructor
  · rintro ⟨qs,h,b⟩
    have y := translate (simpler m) _ _ (fun _ u => reduce u) ((exact _ _ _ _ _).mp h)
    exact ⟨_,y,by simpa using b⟩
  rintro ⟨ps,h,b⟩
  have y := translate (richer m) _ _ (fun a _ => produce m a) h
  exact ⟨_,(exact _ _ _ _ _).mpr y,by simpa using b⟩

#print axioms exact
#print axioms transfer
end Hyperedge
end Envelope
