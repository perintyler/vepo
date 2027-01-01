import NonemptyQueries
namespace Diagnostic
open Shared Receipts Receipts.Policy Classical
variable {P K C L : Type} {n : Nat} {D : Signal P C} {k : P → K} {t A f g : Mask P}
  {R : Family P} {v w : K → L}

def IdentifyD (D : Signal P C) : Nat → Family P → Prop
  | 0, R => one R
  | n+1, R => ∃ t, (∃ x, t x) ∧ IdentifyD D n (yes R t) ∧ ∀ c, IdentifyD D n (bucket D R t c)

theorem noEmpty (x : P) : IdentifyD D n R ↔ Find D n R := by
  induction n generalizing R with
  | zero => rfl
  | succ n ih =>
    constructor
    · rintro ⟨t,_,a,b⟩
      exact ⟨t,ih.mp a,fun c => ih.mp (b c)⟩
    · rintro ⟨t,a,b⟩
      by_cases z : ∃ y, t y
      · exact ⟨t,z,ih.mpr a,fun c => ih.mpr (b c)⟩
      have h : Find D n R := below a (fun i r => ⟨r,fun y m => False.elim (z ⟨y,m⟩)⟩)
      exact ⟨fun _ => True,⟨x,trivial⟩,ih.mpr (below h (fun _ r => r.1)),
        fun _ => ih.mpr (below h (fun _ r => r.1))⟩

theorem stableLaw (x : P) (v0 : L) (varied : Variety L) (color : Mask P → C)
    (proper : ∀ f, R f → f≠nilMask) (gap : Gap id R) (many : ¬ one R) (n : Nat) :
    (∃ tree : Query P C L (n+1), NonemptyCalls tree ∧
      ExactD (fun _ f => color f) id (withNone R) tree) ↔
      IdentifyD (fun _ f => color f) n R := by
  rw [noEmpty x]
  cases n with
  | succ n => exact release x v0 varied color proper gap n
  | zero =>
    constructor
    · rintro ⟨tree,_,p⟩
      exact forget ((exactCondition v0 varied proper (hardOfGap gap)).mp ⟨tree,p⟩)
    · intro h; exact False.elim (many h)

def InjectiveOn (c : Mask P → C) (R : Family P) :=
  ∀ f g, R f → R g → c f=c g → f=g

theorem oneProbe (color : Mask P → C) (gap : Hard k R) :
    Find (fun _ f => color f) 1 R ↔
      ∃ i, InjectiveOn color (fun j => R j ∧ j≠i) := by
  constructor
  · rintro ⟨t,a,b⟩
    by_cases z : ∃ i, yes R t i
    · obtain ⟨i,m⟩ := z
      refine ⟨i,?_⟩
      rintro j l ⟨u,p⟩ ⟨y,q⟩ e
      exact b (color l) j l ⟨u,fun c => p (a _ _ ⟨u,c⟩ m),e⟩
        ⟨y,fun c => q (a _ _ ⟨y,c⟩ m),rfl⟩
    · refine ⟨nilMask,?_⟩
      intro j l u y e
      exact b (color l) j l ⟨u.1,fun c => z ⟨_,u.1,c⟩,e⟩ ⟨y.1,fun c => z ⟨_,y.1,c⟩,rfl⟩
  · rintro ⟨i,h⟩
    by_cases z : R i
    · have e : ∀ j, yes R (live i) j → j=i := by
        intro j a
        exact Classical.byContradiction fun ne =>
          gap i j z a.1 (Ne.symm ne) (fun x l => ⟨x,⟨l,a.2 x l⟩,rfl⟩)
      refine ⟨live i,fun j l u y => (e j u).trans (e l y).symm,?_⟩
      have q (c) (j) (a : bucket (fun _ f => color f) R (live i) c j) : j≠i := by
        rintro rfl
        exact a.2.1 (fun _ m => m)
      exact fun c j l u y => h j l ⟨u.1,q c j u⟩ ⟨y.1,q c l y⟩ (u.2.2.trans y.2.2.symm)
    · refine ⟨fun _ => True,?_,?_⟩
      · intro j l u y
        funext p
        exact propext (iff_of_false (u.2 p trivial) (y.2 p trivial))
      · exact fun _ j l u y => h j l ⟨u.1,fun e => z (e ▸ u.1)⟩
          ⟨y.1,fun e => z (e ▸ y.1)⟩ (u.2.2.trans y.2.2.symm)

#print axioms stableLaw
#print axioms oneProbe
end Diagnostic
