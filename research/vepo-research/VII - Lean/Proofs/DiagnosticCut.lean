import DiagnosticTree
namespace Diagnostic
open Shared Receipts Receipts.Policy Classical
variable {P K C L : Type} {n : Nat} {D : Signal P C} {k : P → K} {t A f g : Mask P}
  {R : Family P} {v w : K → L}

def Find (D : Signal P C) : Nat → Family P → Prop
  | 0, R => one R
  | n+1, R => ∃ t, Find D n (yes R t) ∧ ∀ c, Find D n (bucket D R t c)

def Ready (D : Signal P C) (k : P → K) : Nat → Family P → Mask P → Prop
  | 0, R, A => one R ∧ ∀ f, R f → paid k A f
  | n+1, R, A => ∃ t, Ready D k n (yes R t) (add A t) ∧ ∀ c, Find D n (bucket D R t c)

theorem below {S : Family P} (p : Find D n R) (sub : ∀ f, S f → R f) : Find D n S := by
  induction n generalizing R S with
  | zero => exact fun f g x y => p f g (sub f x) (sub g y)
  | succ n ih =>
    obtain ⟨t,a,b⟩ := p
    exact ⟨t,ih a (fun _ r => ⟨sub _ r.1,r.2⟩),
      fun c => ih (b c) (fun _ r => ⟨sub _ r.1,r.2⟩)⟩

theorem afterFailure (p : Find D n R) : Pay D k (n+1) R A := by
  induction n generalizing R A with
  | zero =>
    have h : one R := p
    by_cases z : ∃ f, R f
    · obtain ⟨i,b⟩ := z
      refine ⟨live i,⟨fun x y a c => h x y a.1 c.1,?_⟩,fun c =>
        ⟨fun x y a d => h x y a.1 d.1,?_⟩⟩
      · intro f a x r
        cases h f i a.1 b
        exact ⟨x,Or.inr r,rfl⟩
      · intro f a
        cases h f i a.1 b
        exact False.elim (a.2.1 (fun _ m => m))
    · have u : ∀ f, R f → paid k A f := fun f r => False.elim (z ⟨f,r⟩)
      exact ⟨nilMask,⟨fun x y a b => h x y a.1 b.1, fun f a => False.elim (z ⟨f,a.1⟩)⟩,
        fun _ => ⟨fun x y a b => h x y a.1 b.1, fun f a => u f a.1⟩⟩
  | succ n ih =>
    obtain ⟨t,a,b⟩ := p
    exact ⟨t,ih a,fun c => ih (b c)⟩

def common (f g : Mask P) : Mask P := fun x => ¬f x ∧ ¬g x

def Hard (k : P → K) (R : Family P) :=
  ∀ f g, R f → R g → f ≠ g → ¬paid k (common f g) f

theorem hardOfGap (h : Gap k R) : Hard k R := by
  intro i j a b ne got
  obtain ⟨x,l,m⟩ := h i j a b ne
  obtain ⟨y,z,u⟩ := got x l
  exact z.2 (m y u)

theorem unpayable (gap : Hard k R) (safe : SafeSeen R A) (a : R f) (b : R g)
    (diff : f≠g) : ¬paid k A f := by
  intro got
  apply gap f g a b diff
  intro x r
  obtain ⟨y,z,u⟩ := got x r
  exact ⟨y,⟨safe f a y z,safe g b y z⟩,u⟩

theorem oneLeft (p : Pay D k 1 R A) (gap : Hard k R) (safe : SafeSeen R A) : one R := by
  obtain ⟨t,s,b⟩ := p
  intro i j a d
  apply Classical.byContradiction
  intro ne
  have c : ∀ x, R x → ¬paid k A x → Clear t x := by
    intro x r m
    apply Classical.byContradiction
    intro z
    exact m ((b (D t x)).2 x ⟨r,z,rfl⟩)
  exact ne (s.1 i j ⟨a,c i a (unpayable gap safe a d ne)⟩
    ⟨d,c j d (unpayable gap safe d a (Ne.symm ne))⟩)

theorem truncateD (p : Pay D k (n+1) R A) (gap : Hard k R) (safe : SafeSeen R A) :
    Find D n R := by
  induction n generalizing R A with
  | zero => exact oneLeft p gap safe
  | succ n ih =>
    obtain ⟨t,s,b⟩ := p
    exact ⟨t,ih s (fun x y a d => gap x y a.1 d.1)
      (fun x a y m => Or.elim m (safe x a.1 y) (a.2 y)),
      fun c => ih (b c) (fun x y a d => gap x y a.1 d.1) (fun x a => safe x a.1)⟩

#print axioms truncateD
end Diagnostic
