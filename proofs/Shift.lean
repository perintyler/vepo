import FinalCall
namespace Receipts
namespace Policy
open Shared
variable {P K : Type} {key : P → K} {R : Family P} {A f g : Mask P} {n : Nat}

def withNone (R : Family P) : Family P := fun f => R f ∨ f=nilMask
def Gap (key : P → K) (R : Family P) :=
  ∀ f g, R f → R g → f ≠ g → ∃ x, ¬ f x ∧ ∀ y, key y=key x → g y

theorem noneClear (t : Mask P) : Clear t nilMask := fun _ _ a => a

theorem finalAbsence (p : paid key A f) :
    Solve key (n+1) (fun g => g=f ∨ g=nilMask) A := by
  induction n with
  | succ _ ih => exact pad ih
  | zero =>
    by_cases h : ∃ x, f x
    · obtain ⟨x,m⟩ := h
      exact last.mpr (Or.inr ⟨nilMask,f,⟨Or.inr rfl,Or.inl rfl,fun _ e => e.symm⟩,
        ⟨x,fun a => a,m⟩,p⟩)
    · have e : f=nilMask := by
        funext x
        exact propext ⟨fun m => False.elim (h ⟨_,m⟩),fun a => False.elim a⟩
      subst f
      apply single
      intro i j p q
      simp at p q
      exact p.trans q.symm

/-- Lift any identification tree for multiple damaged worlds. If a
    success branch isolates f, ask for all paths live in f right there. -/
theorem upper (h : Identify n R) (many : ¬ one R) :
    Solve key (n+1) (withNone R) A := by
  induction n generalizing R A with
  | zero => exact False.elim (many h)
  | succ n ih =>
    obtain ⟨t,l,r⟩ := h
    have err : ∀ u, (∀ f, yes R t f → Clear u f) → Solve key (n+1) (no (withNone R) u) A := by
      intro u sub
      refine restrict (after (key:=key) (A:=A) r) ?_ (fun _ a => a)
      rintro f ⟨hf,b⟩
      have r := Or.resolve_right hf (by rintro rfl; exact b (noneClear u))
      exact ⟨r,fun c => b (sub f ⟨r,c⟩)⟩
    by_cases s : one (yes R t)
    · by_cases z : ∃ f, yes R t f
      · obtain ⟨f,hf⟩ := z
        have sub : Sub t (live f) := hf.2
        have got : paid key (add A (live f)) f := fun x a => ⟨x,Or.inr a,rfl⟩
        refine ⟨live f,restrict (finalAbsence got) ?_ (fun _ a => a),err _ ?_⟩
        rintro g ⟨a|a,b⟩
        · exact Or.inl (s g f ⟨a,fun x m => b x (sub x m)⟩ hf)
        · exact Or.inr a
        · intro g a
          cases s g f a hf
          exact fun _ m => m
      · refine ⟨t,single ?_,err _ (fun _ a => a.2)⟩
        have e : ∀ f, yes (withNone R) t f → f=nilMask :=
          fun f a => Or.resolve_left a.1 (fun b => z ⟨f,b,a.2⟩)
        exact fun i j a b => (e i a).trans (e j b).symm
    · refine ⟨t,restrict (ih (A:=add A t) l s) ?_ (fun _ a => a),err _ (fun _ a => a.2)⟩
      rintro f ⟨a|a,b⟩
      · exact Or.inl ⟨a,b⟩
      · exact Or.inr a

def SafeSeen (R : Family P) (A : Mask P) := ∀ f, R f → Clear A f

theorem truncate (s : Solve key (n+1) R A) (gap : Gap key R)
    (safe : SafeSeen R A) : Identify n R := by
  induction n generalizing R A with
  | zero =>
    rcases last.mp s with h|⟨f,g,⟨a,b,_⟩,⟨x,c,d⟩,p⟩
    · exact h
    · have e : g ≠ f := by rintro rfl; contradiction
      obtain ⟨u,l,t⟩ := gap g f b a e
      obtain ⟨y,m,z⟩ := p u l
      exact False.elim (safe f a y m (t y z))
  | succ n ih =>
    obtain ⟨t,l,r⟩ := s
    refine ⟨t,ih l (fun i j a b => gap i j a.1 b.1) ?_,
      ih r (fun i j a b => gap i j a.1 b.1) (fun i a => safe i a.1)⟩
    exact fun i a x m => Or.elim m (safe i a.1 x) (a.2 x)

theorem shift (many : ¬ one R) (gap : Gap key R) :
    (∃ tree : Tree P (n+1), Exact (withNone R) key tree) ↔ Identify n R := by
  rw [equivalence]
  exact ⟨fun s => truncate
    (restrict s (fun _ a => Or.inl a) (fun _ a => a)) gap (fun _ _ _ a => False.elim a),
    fun h => upper h many⟩

theorem distinctKeys :
    Gap (id : P → P) R ↔ ∀ f g, R f → R g → f ≠ g → ¬ Sub g f := by
  constructor
  · intro a f g b c e t
    obtain ⟨x,l,p⟩ := a f g b c e
    exact l (t _ (p x rfl))
  · intro a f g b c e
    apply Classical.byContradiction
    intro z
    apply a f g b c e
    intro x h
    exact Classical.byContradiction fun t =>
      z ⟨x,t,fun y eq => (show y=x from eq).symm ▸ h⟩

#print axioms upper
#print axioms shift
#print axioms distinctKeys
end Policy
end Receipts
