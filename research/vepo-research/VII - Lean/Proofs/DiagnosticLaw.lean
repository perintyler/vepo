import DiagnosticCut
namespace Diagnostic
open Shared Receipts Receipts.Policy Classical
variable {P K C L : Type} {n : Nat} {D : Signal P C} {k : P → K} {t A f g : Mask P}
  {R : Family P} {v w : K → L}

theorem absentYes (R : Family P) (t : Mask P) :
    yes (withNone R) t = withNone (yes R t) := by
  funext i
  apply propext
  constructor
  · rintro ⟨a|rfl,c⟩
    · exact Or.inl ⟨a,c⟩
    · exact Or.inr rfl
  · rintro (⟨a,c⟩|rfl)
    · exact ⟨Or.inl a,c⟩
    · exact ⟨Or.inr rfl,noneClear _⟩

theorem absentNo (D : Signal P C) (R : Family P) (t : Mask P) (c : C) :
    bucket D (withNone R) t c = bucket D R t c := by
  funext i
  apply propext
  constructor
  · rintro ⟨a|rfl,z,b⟩
    · exact ⟨a,z,b⟩
    · exact False.elim (z (noneClear _))
  · exact fun h => ⟨Or.inl h.1,h.2⟩

theorem liveEnd (p : Ready D k n R A) : Pay D k (n+1) (withNone R) A := by
  induction n generalizing R A with
  | zero =>
    let all : Mask P := fun _ => True
    have e : ∀ x, yes (withNone R) all x → x=nilMask := by
      intro x m
      funext y
      exact propext (iff_of_false (m.2 y trivial) (by simp [nilMask]))
    refine ⟨all,⟨fun x y a b => (e x a).trans (e y b).symm,
      fun _ _ z _ => ⟨z,.inr trivial,rfl⟩⟩,?_⟩
    intro c
    rw [absentNo]
    exact ⟨fun x y a b => p.1 x y a.1 b.1, fun f a => p.2 f a.1⟩
  | succ n ih =>
    obtain ⟨t,s,b⟩ := p
    refine ⟨t,?_,?_⟩
    · rw [absentYes]; exact ih s
    · intro c; rw [absentNo]; exact afterFailure (b c)

theorem finish (p : Pay D k (n+1) (withNone R) A)
    (proper : ∀ f, R f → f≠nilMask) (gap : Hard k R) (safe : SafeSeen R A) :
    Ready D k n R A := by
  induction n generalizing R A with
  | zero =>
    obtain ⟨t,s,b⟩ := p
    have got : ∀ f, R f → paid k A f := by
      intro i r
      have e : ¬Clear t i := fun c =>
        proper i r (s.1 _ _ ⟨Or.inl r,c⟩ ⟨Or.inr rfl,noneClear t⟩)
      exact (b (D t i)).2 i ⟨Or.inl r,e,rfl⟩
    exact ⟨fun i j a d => Classical.byContradiction
      (fun ne => unpayable gap safe a d ne (got i a)),got⟩
  | succ n ih =>
    obtain ⟨t,s,b⟩ := p
    rw [absentYes] at s
    refine ⟨t,ih s (fun x r => proper x r.1) (fun x y a d => gap x y a.1 d.1)
      (fun x r y m => Or.elim m (safe x r.1 y) (r.2 y)),?_⟩
    intro c
    have z := b c
    rw [absentNo] at z
    exact truncateD z (fun x y a d => gap x y a.1 d.1) (fun x r => safe x r.1)

theorem exactCondition (v0 : L) (varied : Variety L)
    (proper : ∀ f, R f → f≠nilMask) (gap : Hard k R) :
    (∃ tree : Query P C L (n+1), ExactD D k (withNone R) tree) ↔ Ready D k n R nilMask := by
  rw [complete v0 varied]
  exact ⟨fun p => finish p proper gap (fun _ _ _ e => False.elim e),liveEnd⟩

theorem forget (p : Ready D k n R A) : Find D n R := by
  induction n generalizing R A with
  | zero => exact p.1
  | succ n ih =>
    obtain ⟨t,s,b⟩ := p
    exact ⟨t,ih s,b⟩
#print axioms exactCondition
end Diagnostic
