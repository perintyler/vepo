import FixedBlocked
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

namespace Jump

structure Request where
  sources : Word
  bound : Nat
  old : Winners.Table
  new : Winners.Table
  patch : List (Nat × Nat)

variable {r : Request} {p q : Nat → Prop}
def H (r : Request) : Graph := fun x y => (x,y)∈r.patch
def Common (r : Request) : Graph := fun x y =>
  Allowed r.sources r.bound r.old x y ∧ Allowed r.sources r.bound r.new x y ∧ ¬H r x y

def Pair (r : Request) (E : Graph) :=
  Real r.sources r.bound r.old E ∧ Real r.sources r.bound r.new (union E (H r)) ∧
  ∀ x y, E x y → ¬H r x y

def Valid (r : Request) :=
  Metric r.sources r.bound r.old ∧ Metric r.sources r.bound r.new ∧
  Sub (H r) (Allowed r.sources r.bound r.new)

def Provide (ids : Word) (T : Winners.Table) (E : Graph) (j : Nat) (p : Nat → Prop) :=
  ∀ i∈ids, ∀ d, T i j=some (d+1) → ∃ x, p x ∧ T i x=some d ∧ E x j

def Need (r : Request) (j : Nat) (p : Nat → Prop) :=
  (∀ x, H r x j → p x) ∧
  Provide r.sources r.old (Common r) j p ∧
  Provide r.sources r.new (union (Common r) (H r)) j p

theorem mono (a : Need r j p) (h : ∀ x, p x → q x) : Need r j q := by
  have up {T E} (t : Provide r.sources T E j p) : Provide r.sources T E j q := by
    intro i m d s
    obtain ⟨x,u,v,w⟩ := t _ m _ s
    exact ⟨x,h _ u,v,w⟩
  exact ⟨fun _ e => h _ (a.1 _ e),up a.2.1,up a.2.2⟩

theorem required (t : Pair r E) :
    Valid r ∧ Sub E (Common r) ∧
    ∀ j<r.bound, Need r j (fun x => union E (H r) x j) := by
  obtain ⟨a,b,f⟩ := t
  have u := necessaryRule a
  have v := necessaryRule b
  have sub : Sub E (Common r) :=
    fun x y e => ⟨u.legal _ _ e,v.legal _ _ (.inl e),f x y e⟩
  refine ⟨⟨necessary a.1.1 a.2,necessary b.1.1 b.2,fun _ _ e => v.legal _ _ (.inr e)⟩,
    sub,fun j l => ⟨fun _ e => .inr e,?_,?_⟩⟩
  · intro i m d s
    obtain ⟨x,g,e⟩ := u.tight _ m _ l _ s
    exact ⟨x,.inl e,g,sub _ _ e⟩
  intro i m d s
  obtain ⟨x,g,e⟩ := v.tight _ m _ l _ s
  exact ⟨x,e,g,Or.imp (sub _ _) id e⟩

def select (r : Request) (F : Graph) : Graph := fun x y => Common r x y ∧ F x y

theorem sufficient (v : Valid r) (h : ∀ j<r.bound, Need r j (fun x => F x j)) :
    Pair r (select r F) ∧ Sub (union (select r F) (H r)) F := by
  obtain ⟨a,b,c⟩ := v
  refine ⟨⟨sufficientRule ⟨a.inside,a.self,a.zero,fun _ _ t => t.1.1,?_⟩,
    sufficientRule ⟨b.inside,b.self,b.zero,?_,?_⟩,fun _ _ t => t.1.2.2⟩,?_⟩
  · intro i m j l d s
    obtain ⟨x,p,q,g⟩ := (h j l).2.1 i m d s
    exact ⟨x,q,g,p⟩
  · intro x y e
    exact Or.elim e (fun t => t.1.2.1) (c _ _)
  · intro i m j l d s
    obtain ⟨x,p,q,g⟩ := (h j l).2.2 i m d s
    exact ⟨x,q,Or.imp (fun u => ⟨u,p⟩) id g⟩
  intro x y e
  exact Or.elim e (fun t => t.2) (fun t => (h y (c _ _ t).2.1).1 x t)

theorem unrestricted :
    (∃ E, Pair r E) ↔ Valid r ∧ ∀ j<r.bound, Need r j (fun _ => True) := by
  constructor
  · rintro ⟨_,t⟩
    exact ⟨(required t).1,fun j l => mono ((required t).2.2 _ l) (fun _ _ => trivial)⟩
  rintro ⟨v,h⟩
  exact ⟨_,(sufficient (F:=fun _ _ => True) v h).1⟩

#print axioms required
#print axioms sufficient
#print axioms unrestricted
end Jump
end Fixed
end Geometry
end Rewire
end Envelope
