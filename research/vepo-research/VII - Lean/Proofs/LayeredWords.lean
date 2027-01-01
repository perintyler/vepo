import Bottleneck
namespace Siblings
variable {V E I A O X : Type}

namespace Menu
variable {T : Type} {n m : Nat}

structure Arc (T A : Type) where
  start : Nat
  tag : T
  body : List A

abbrev Menu (T A : Type) := Nat → T → List A → Prop
abbrev Node := Nat × Nat

def graph (M : Menu T A) : Graph Node (Arc T A) where
  edge u e v := M u.1 e.tag e.body ∧ u.2=e.start ∧
    v.1=u.1+1 ∧ v.2=u.2+e.body.length

def expand (es : List (Arc T A)) := (es.map Arc.body).flatten

def Contains (start : Nat) (body : List A) (i : Nat) (v : A) :=
  ∃ j : Nat, start+j=i ∧ body[j]?=some v

def paint (n : Nat) (e : Arc T A) (i : Fin n) (v : A) :=
  Contains e.start e.body i.val v

theorem split (a : Nat) (l r : List A) (i : Nat) (v : A) :
    Contains a (l++r) i v ↔ Contains a l i v ∨ Contains (a+l.length) r i v := by
  constructor
  · rintro ⟨j,b,h⟩
    by_cases e : j<l.length
    · exact .inl ⟨j,b,by rwa [List.getElem?_append_left e] at h⟩
    · exact .inr ⟨j-l.length,by omega,by
        rwa [List.getElem?_append_right (Nat.le_of_not_lt e)] at h⟩
  · rintro (⟨j,b,h⟩|⟨j,b,h⟩)
    · have l := (List.getElem?_eq_some_iff.mp h).choose
      exact ⟨j,b,by rwa [List.getElem?_append_left l]⟩
    · exact ⟨l.length+j,by omega,by
        rw [List.getElem?_append_right (by omega),Nat.add_sub_cancel_left,h]⟩

variable {M : Menu T A} {es : List (Arc T A)} {s t : Node}
theorem lengths (h : Walk (graph M) s es t) :
    t.1=s.1+es.length ∧ t.2=s.2+(expand es).length := by
  induction h with
  | nil => simp [expand]
  | cons a _ ih =>
    simp [graph] at a
    simp [expand] at ih ⊢
    omega

theorem spellsAt (h : Walk (graph M) s es t) (i : Nat) (v : A) :
    (∃ e∈es, Contains e.start e.body i v) ↔ Contains s.2 (expand es) i v := by
  induction h with
  | nil => simp [Contains,expand]
  | @cons u w t e es a _ ih =>
    obtain ⟨_,d,_,l⟩ := a
    change (∃ f∈e::es, Contains f.start f.body i v) ↔
      Contains u.2 (e.body++expand es) i v
    rw [split,← l,← ih,d]
    simp

abbrev Choice (M : Menu T A) (m n : Nat) :=
  {es : List (Arc T A) // Walk (graph M) (0,0) es (m,n)}

def word (z : Choice M m n) (i : Fin n) :=
  (expand z.val)[i.val]'(by have e : n=0+(expand z.val).length := (lengths z.property).2; omega)

theorem spells (z : Choice M m n) : Spells (paint n) z.val (word z) := by
  intro i v
  unfold paint
  rw [spellsAt z.property]
  change Contains 0 (expand z.val) i.val v ↔ _
  simp [Contains,List.getElem?_eq_some_iff,word]
  exact ⟨fun ⟨_,h⟩ => h,fun h => ⟨by
    have e : n=0+(expand z.val).length := (lengths z.property).2
    omega,h⟩⟩

theorem model (M : Menu T A) (m n : Nat) :
    Model (graph M) (0,0) (m,n) (paint n) (fun _ : Choice M m n => True) word :=
  ⟨fun z _ => ⟨_,z.property,spells z⟩,fun es h => ⟨⟨es,h⟩,trivial,spells ⟨es,h⟩⟩⟩
#print axioms model
end Menu
end Siblings
