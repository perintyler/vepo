import Policy
namespace Receipts
namespace Policy
open Shared
variable {P K : Type} {key : P → K} {R S : Family P} {A B f g : Mask P} {n : Nat}

def live (f : Mask P) : Mask P := fun x => ¬ f x
def empty (R : Family P) := ¬ ∃ f, R f
def pair (R : Family P) (f g : Mask P) :=
  R f ∧ R g ∧ (∀ h, R h → h=f ∨ h=g)

theorem restrict (s : Solve key n R A) (small : ∀ f, S f → R f)
    (more : Sub A B) : Solve key n S B := by
  induction n generalizing A B R S with
  | zero =>
    obtain ⟨u,t⟩ := s
    refine ⟨fun f g a b => u f g (small f a) (small g b),?_⟩
    intro f a x m
    obtain ⟨y,i,e⟩ := t _ (small f a) x m
    exact ⟨y,more y i,e⟩
  | succ n ih =>
    obtain ⟨t,u,v⟩ := s
    exact ⟨t,ih u (fun f h => ⟨small f h.1,h.2⟩) (fun _ h => Or.imp_left (more _) h),
      ih v (fun f h => ⟨small f h.1,h.2⟩) more⟩

theorem pad (s : Solve key n R A) : Solve key (n+1) R A :=
  ⟨nilMask,restrict s (fun _ r => r.1) (fun _ a => Or.inl a),
    restrict s (fun _ r => r.1) (fun _ a => a)⟩

theorem free (s : empty R) : Solve key n R A := by
  induction n with
  | zero => exact ⟨fun f _ r _ => False.elim (s ⟨f,r⟩),fun f r => False.elim (s ⟨f,r⟩)⟩
  | succ _ ih => exact pad ih

theorem single (s : one R) : Solve key (n+1) R A := by
  induction n with
  | succ _ ih => exact pad ih
  | zero =>
    by_cases e : ∃ f, R f
    · obtain ⟨f,r⟩ := e
      refine ⟨live f,⟨fun _ _ a b => s _ _ a.1 b.1,?_⟩,
        free (fun ⟨g,h⟩ => h.2 ?_)⟩
      · rintro g ⟨a,_⟩ x u
        cases s g f a r
        exact ⟨x,Or.inr u,rfl⟩
      · cases s g f h.1 r
        exact fun _ z => z
    · exact free e

/-- f would succeed, g would erase. No condition on prior payments in f. -/
theorem last :
    Solve key 1 R A ↔ one R ∨
      ∃ f g, pair R f g ∧ (∃ x, ¬ f x ∧ g x) ∧ paid key A g := by
  constructor
  · rintro ⟨t,⟨s,_⟩,⟨e,p⟩⟩
    by_cases u : ∃ f, yes R t f
    · obtain ⟨f,a,b⟩ := u
      by_cases v : ∃ g, no R t g
      · obtain ⟨g,c,d⟩ := v
        refine Or.inr ⟨f,g,⟨a,c,fun h r => ?_⟩,?_,p g ⟨c,d⟩⟩
        · by_cases l : Clear t h
          · exact Or.inl (s h f ⟨r,l⟩ ⟨a,b⟩)
          · exact Or.inr (e h g ⟨r,l⟩ ⟨c,d⟩)
        · apply Classical.byContradiction
          exact fun z => d (fun x m r => z ⟨x,b x m,r⟩)
      · have y : ∀ h, R h → yes R t h :=
          fun h r => ⟨r,Classical.byContradiction fun l => v ⟨h,r,l⟩⟩
        exact Or.inl (fun i j r t => s i j (y i r) (y j t))
    · have z : ∀ h, R h → no R t h := fun h r => ⟨r,fun l => u ⟨h,r,l⟩⟩
      exact Or.inl (fun i j r t => e i j (z i r) (z j t))
  · rintro (s|⟨f,g,⟨_,_,worlds⟩,⟨x,a,b⟩,p⟩)
    · exact single s
    have y : ∀ h, yes R (live f) h → h=f := by
      intro h r
      exact (worlds h r.1).resolve_right (fun z => r.2 x a (z.symm ▸ b))
    have z : ∀ h, no R (live f) h → h=g := by
      intro h r
      exact (worlds h r.1).resolve_left (by rintro rfl; exact r.2 fun _ m => m)
    refine ⟨live f,⟨fun i j u v => (y i u).trans (y j v).symm,?_⟩,
      ⟨fun i j u v => (z i u).trans (z j v).symm,?_⟩⟩
    · intro h r i e
      cases y h r
      exact ⟨i,Or.inr e,rfl⟩
    · intro h r
      cases z h r
      exact p

theorem knows (s : Solve key n R A) : Identify n R := by
  induction n generalizing R A with
  | zero => exact s.1
  | succ _ ih =>
    obtain ⟨t,l,r⟩ := s
    exact ⟨t,ih l,ih r⟩

theorem after (h : Identify n R) : Solve key (n+1) R A := by
  induction n generalizing R A with
  | zero => exact single h
  | succ _ ih =>
    obtain ⟨t,l,r⟩ := h
    exact ⟨t,ih l,ih r⟩

#print axioms last
#print axioms after
end Policy
end Receipts
