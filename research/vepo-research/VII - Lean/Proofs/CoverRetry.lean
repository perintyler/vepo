import ConflictPrice
namespace Envelope
namespace AdaptiveCover
open Transcript PairOracle Conflicts
variable {Q R X I : Type} {m k e : Nat} {P : I → Nat → Prop} {F : I → Nat → X}

def Legal (f : Q → R) (A : X → Prop) : Tree Q (Option R) X → Nat → Nat → Prop
  | .stop y,_,_ => A y
  | .ask _ _,_,0 => False
  | .ask q step,e,k+1 => Legal f A (step (some (f q))) e k ∧
      (0<e → Legal f A (step none) (e-1) k)

def Solve (m : Nat) (f : Nat → Q → R) (A : Nat → X → Prop) (e k : Nat) :=
  ∃ t, ∀ i, Scalar.privateID m i → Legal (f i) (A i) t e k

theorem burn {f : Q → R} {A : X → Prop} {t : Tree Q (Option R) X}
    (h : Legal f A t e k) :
    A (readout f (Retry.burn e t)) ∧ (trace f (Retry.burn e t)).length ≤ k-e := by
  induction t generalizing e k with
  | stop => exact ⟨h,Nat.zero_le _⟩
  | ask q step ih =>
    cases k with
    | zero => exact (show False from h).elim
    | succ k =>
      cases e with
      | zero =>
        obtain ⟨v,b⟩ := ih _ h.1
        exact ⟨v,Nat.succ_le_succ b⟩
      | succ e =>
        simpa only [Retry.burn,Nat.succ_sub_succ_eq_sub,Nat.sub_zero] using ih _ (h.2 (Nat.succ_pos _))

theorem accept {f : Q → R} {A : X → Prop} {y : X} {t : Tree Q (Option R) X}
    (h : Retry.Robust f y t e k) (a : A y) : Legal f A t e k := by
  induction t generalizing e k with
  | stop => exact (show _=y from h) ▸ a
  | ask q step ih =>
    cases k with
    | zero => exact (show False from h).elim
    | succ k => exact ⟨ih _ h.1,fun p => ih _ (h.2 p)⟩

theorem deterministic (m : Nat) (f : Nat → Q → R) (A : Nat → X → Prop) (e k : Nat) :
    Solve m f A e k ↔
      ∃ G : Nat → X, (∀ i, Scalar.privateID m i → A i (G i)) ∧
        Can m f (Promise.Task (Scalar.privateID m) G (k-e)) := by
  constructor
  · rintro ⟨t,h⟩
    refine ⟨fun i => readout (f i) (Retry.burn e t),fun i p => (burn (h i p)).1,
      Retry.burn e t,fun i _ p => ⟨rfl,(burn (h i p)).2⟩⟩
  rintro ⟨G,a,u⟩
  obtain ⟨t,h⟩ := (Retry.exact m f (Scalar.privateID m) G e k).mpr u
  exact ⟨t,fun i p => accept (h i p.2 p) (a i p)⟩

#print axioms deterministic
end AdaptiveCover
end Envelope
