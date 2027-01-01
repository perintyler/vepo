import Shift
namespace Diagnostic
open Shared Receipts Receipts.Policy Classical
abbrev Signal (P C : Type) := Mask P → Mask P → C
abbrev ReplyD (P C L : Type) := (P → Option L) ⊕ C

inductive Query (P C L : Type) : Nat → Type
  | stop : Query P C L 0
  | ask {n} (t : Mask P) (rest : ReplyD P C L → Query P C L n) : Query P C L (n+1)

variable {P K C L : Type}

def bucket (D : Signal P C) (R : Family P) (t : Mask P) (c : C) : Family P :=
  fun f => R f ∧ ¬Clear t f ∧ D t f=c

def Pay (D : Signal P C) (k : P → K) : Nat → Family P → Mask P → Prop
  | 0, R, A => one R ∧ ∀ f, R f → paid k A f
  | n+1, R, A => ∃ t, Pay D k n (yes R t) (add A t) ∧ ∀ c, Pay D k n (bucket D R t c) A

noncomputable def labels (k : P → K) (v : K → L) (t : Mask P) : P → Option L :=
  fun x => if t x then some (v (k x)) else none

noncomputable def answer (D : Signal P C) (k : P → K) (f : Mask P) (v : K → L) (t : Mask P) :
    ReplyD P C L :=
  if Clear t f then .inl (labels k v t) else .inr (D t f)

noncomputable def trace (D : Signal P C) (k : P → K) (f : Mask P) (v : K → L) :
    {n : Nat} → Query P C L n → List (ReplyD P C L)
  | _, .stop => []
  | _, .ask t rest =>
    let r := answer D k f v t
    r :: trace D k f v (rest r)

def Agree (k : P → K) (t : Mask P) (v w : K → L) := ∀ x, t x → v (k x)=w (k x)

variable {n : Nat} {D : Signal P C} {k : P → K} {t A f g : Mask P} {R : Family P}
  {v w : K → L}

def Correct (D : Signal P C) (k : P → K) (R : Family P) (A : Mask P) (v : K → L)
    (tree : Query P C L n) :=
  ∀ f g w, R f → R g → Agree k A v w →
    trace D k f v tree=trace D k g w tree → f=g ∧ Agree k (live f) v w

def ExactD (D : Signal P C) (k : P → K) (R : Family P) (tree : Query P C L n) :=
  ∀ f v g w, R f → R g →
    trace D k f v tree=trace D k g w tree → f=g ∧ Agree k (live f) v w

theorem start (tree : Query P C L n) :
    ExactD D k R tree ↔ ∀ v, Correct D k R nilMask v tree :=
  ⟨fun h v f g w a b _ => h f v g w a b,
   fun h f v g w a b => h v f g w a b (fun _ e => False.elim e)⟩

theorem labelsEq : labels k v t=labels k w t ↔ Agree k t v w := by
  constructor
  · intro e x a; simpa [labels,a] using congrFun e x
  · intro h; funext x
    by_cases a : t x
    · simp [labels,a,h x a]
    · simp [labels,a]

def Variety (L : Type) := ∀ x : L, ∃ y, y≠x

theorem lastD (varied : Variety L) :
    Correct D k R A v .stop ↔ Pay D k 0 R A := by
  constructor
  · intro h
    refine ⟨fun f g a b => (h f g v a b (fun _ _ => rfl) rfl).1,?_⟩
    intro f a x l
    apply Classical.byContradiction
    intro no
    obtain ⟨z,d⟩ := varied (v (k x))
    let w (i : K) := if i=k x then z else v i
    have e : Agree k A v w := by
      intro y m
      have ne : k y≠k x := fun eq => no ⟨y,m,eq⟩
      simp [w,ne]
    have u := (h f f w a a e rfl).2 x l
    exact d (by simpa [w] using u.symm)
  · rintro ⟨oneR,got⟩ f g w a b e _
    refine ⟨oneR _ _ a b,?_⟩
    intro x m
    obtain ⟨y,i,z⟩ := got f a x m
    rw [← z]
    exact e y i
#print axioms lastD
end Diagnostic
