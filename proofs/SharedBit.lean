import LiteralForm
namespace Menus
open Shared
variable {X Y Z I J H A B V : Type} {k l n : Nat}

def options (f : X → I → A) : Mask (I → A) := fun w => ∃ x, f x=w

def tag (f : X → I → A) (c : X → A) (x : X) : Option I → A
  | none => c x
  | some i => f x i

def coupled (f g : X → I → A) (a b : A) (k : Nat) :=
  ∀ decideBit : X → Bool,
    let c (x) := if decideBit x then a else b
    Equal (Views (Option I) A k) (options (tag f c)) (options (tag g c))

theorem readAt {f g : X → I → A} (js : List I) (s : js.length≤k)
    (e : Equal (Views I A k) (options f) (options g)) (x : X) :
    ∃ y, js.map (f x)=js.map (g y) := by
  obtain ⟨_,⟨y,rfl⟩,z⟩ := (e _ ⟨js,s,js.map (f x),rfl⟩).mp ⟨_,⟨x,rfl⟩,rfl⟩
  exact ⟨y,Eq.symm z⟩

theorem collapse {a b : A} (ne : a≠b) {f g : X → I → A} (w : 2≤k) :
    coupled f g a b k ↔ f=g := by
  classical
  constructor
  · intro h
    funext x i
    let c (y : X) := decide (y=x)
    obtain ⟨y,r⟩ := readAt [none,some i] (by simpa using w) (h c) x
    simp [tag,c] at r
    by_cases t : y=x
    · subst y; exact r.2
    · exact False.elim (ne (by simpa [t] using r.1))
  · rintro rfl
    exact fun _ _ _ => Iff.rfl

theorem widthOne {f g : X → I → A} (a b : A) :
    coupled f g a b 1 ↔ Equal (Views I A 1) (options f) (options g) := by
  have lift {Y : Type} {u v : X → Y → A}
      (t : ∀ x j, ∃ y, u x j=v y j) {q} (p : Views Y A 1 q) :
      Hit (options u) q → Hit (options v) q := by
    obtain ⟨js,h,z,rfl⟩ := p
    rintro ⟨_,⟨x,rfl⟩,rfl⟩
    cases js with
    | nil => exact ⟨_,⟨x,rfl⟩,rfl⟩
    | cons j js =>
      have : js=[] := by simpa using h
      subst js
      obtain ⟨y,w⟩ := t x j
      exact ⟨_,⟨y,rfl⟩,by simp [w]⟩
  have left {u v : X → I → A} (h : coupled u v a b 1) (x : X) (j : I) :
      ∃ y, u x j=v y j := by
    obtain ⟨y,e⟩ := readAt [some j] (by simp) (h (fun _ => true)) x
    exact ⟨y,by simpa [tag] using e⟩
  have right {u v : X → I → A} (h : Equal (Views I A 1) (options u) (options v))
      (c : X → A) (x : X) (j : Option I) : ∃ y, tag u c x j=tag v c y j := by
    cases j with
    | none => exact ⟨x,rfl⟩
    | some j =>
      obtain ⟨y,e⟩ := readAt [j] (by simp) h x
      exact ⟨y,by simpa [tag] using e⟩
  constructor
  · intro h _ p
    exact ⟨lift (left h) p,lift (left (u:=g) (v:=f) (fun c q z => (h c q z).symm)) p⟩
  · intro h c; dsimp only; intro _ p
    exact ⟨lift (right h _) p,lift (right (u:=g) (v:=f) (fun q z => (h q z).symm) _) p⟩

#print axioms collapse
#print axioms widthOne
end Menus
