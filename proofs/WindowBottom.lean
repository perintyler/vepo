import WindowModel
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

def noSpan (ms : Word) (q : Nat) :=
  ∀ x i, 0<i → i<q → ms[x]?=some false → ms[x+i]?=some false → ms[x+q]?≠some false

theorem cleanZero (c : Counts ms q K A) :
    clean ms q 0 ↔ noSpan ms q := by
  constructor
  · intro e x i u v y t b
    have h : [i]∈picks 1 (shifts q) :=
      interior.mpr ⟨rfl,List.pairwise_singleton _ _,by simp [u,v]⟩
    exact e 1 (by omega) _ h [0,i,q] (pickLaw.mpr ⟨rfl,List.Sublist.refl _⟩)
      x (List.mem_range.mpr ((centered.mp c.one x y).2)) (by simp [marked,y,t,b])
  intro e j s xs h ys f x _ p
  obtain ⟨r,b,t⟩ := interior.mp h
  obtain ⟨w,l⟩ := pickLaw.mp f
  have d := l.length_le
  simp only [endsAt,List.length_cons,List.length_append,List.length_nil] at d
  have z := l.eq_of_length (by simp only [endsAt,List.length_cons,List.length_append,List.length_nil];omega)
  subst ys
  match xs with
  | [i] =>
    obtain ⟨u,v⟩ := t i List.mem_cons_self
    simp [endsAt,marked] at p
    exact e x i u v p.1 p.2.1 p.2.2
  | [] | _::_::_ => simp at r d;omega

theorem bottomLaw (a : 0<q) (c : Counts ms q K A) (z : room ms q 0) :
    Model ms q K 0 (rate q A) ↔ noSpan ms q :=
  (priceCriterion a c z).trans (cleanZero c)

#print axioms bottomLaw
end Window
end Layers
end EndTrim
