import LossGap
namespace Envelope
namespace FixedLoss
open PairOracle
variable {Q R α : Type} {k e m a b i j n : Nat} {F : Nat → α}

def Enough (m : Nat) (f : Nat → Q → R) (F : Nat → α) (e : Nat) (qs : List Q) :=
  ∃ decode : List (Option R) → α, ∀ a ≤ m, ∀ w, Seen (f a) qs w e → decode w=F a

def Apart (m : Nat) (f : Nat → Q → R) (F : Nat → α) (n : Nat) (qs : List Q) :=
  ∀ a ≤ m, ∀ b ≤ m, F a≠F b → n ≤ gap (f a) (f b) qs

theorem distance (f : Nat → Q → R) (qs : List Q) :
    Enough m f F e qs ↔ Apart m f F (e+1) qs := by
  constructor
  · rintro ⟨dec,h⟩ a u b v d
    apply Nat.lt_of_not_ge
    intro le
    obtain ⟨w,r,t⟩ := hide le
    exact d ((h a u w r).symm.trans (h b v w t))
  intro h
  classical
  let possible := fun (w : List (Option R)) a => a≤m ∧ Seen (f a) qs w e
  refine ⟨fun w => if z : ∃ a, possible w a then F z.choose else F 0,fun a u w g => ?_⟩
  have z : ∃ a, possible w a := ⟨a,u,g⟩
  simp only [dite_eq_left z]
  obtain ⟨t,r⟩ := z.choose_spec
  exact Classical.byContradiction fun d => Nat.not_lt_of_ge (close r g) (h _ t a u d)

theorem translated {S T : Type} (d : Adapter Q R S T)
    (f : Nat → Q → R) (g : Nat → S → T)
    (h : ∀ a ≤ m, ∀ q, d.recover q (g a (d.question q))=f a q)
    {qs : List Q} (z : Apart m f F n qs) :
    Apart m g F n (qs.map d.question) := by
  intro a u b v p
  refine Nat.le_trans (z a u b v p) ?_
  clear z
  induction qs with
  | nil => exact Nat.le_refl _
  | cons q qs ih =>
    rw [List.map_cons,gap,gap]
    have t : g a (d.question q)=g b (d.question q) → f a q=f b q := by
      intro e
      rw [← h a u q,← h b v q,e]
    grind

def Bounded (m : Nat) (f : Nat → Q → R) (F : Nat → α) (e k : Nat) :=
  ∃ qs, Enough m f F e qs ∧ qs.length ≤ k

theorem same (m : Nat) (F : Nat → α) (e k : Nat) :
    Bounded m (Target.observe m) F e k ↔ Bounded m (oracle m) F e k := by
  constructor
  · rintro ⟨qs,h,l⟩
    exact ⟨_,(distance _ _).mpr (translated (simpler m) _ _ (fun _ u => reduce u)
      ((distance _ _).mp h)),by simpa using l⟩
  rintro ⟨qs,h,l⟩
  exact ⟨_,(distance _ _).mpr (translated (richer m) _ _ (fun a _ => produce m a)
    ((distance _ _).mp h)),by simpa using l⟩

#print axioms distance
#print axioms same
end FixedLoss
end Envelope
