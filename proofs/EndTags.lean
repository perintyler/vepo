import EndSpan
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

noncomputable def num (p : Prop) : Int := if p then 1 else 0

noncomputable def high (a b c : Prop) := num a + 2*num b + num c
noncomputable def mid (a b c : Prop) := num (a∧b) + num (b∧c)
noncomputable def low (a b c : Prop) := 2*num b + num (a∧c)
noncomputable def unit (a b c : Prop) := num (a∧b∧c)

noncomputable def extract (a b c : Prop) :=
  low a b c - 2*mid a b c + unit a b c

theorem projected (a b c : Prop) (e : b → a ∨ c) :
    extract a b c=num (a ∧ c ∧ ¬b) := by
  unfold extract low mid unit num
  grind

def tag (R : X → Nat → Nat → Prop) (x : X) (d l r s : Nat) :=
  ∃ i j, s≤i ∧ i≤s+(d-2) ∧ l≤j ∧ j≤r ∧ R x i j

def outside (R : X → Nat → Nat → Prop) (x : X) (d l r : Nat) :=
  (∃ j, l≤j ∧ j≤r ∧ R x 0 j) ∧
  (∃ j, l≤j ∧ j≤r ∧ R x d j) ∧
  ¬∃ i j, 0<i ∧ i<d ∧ l≤j ∧ j≤r ∧ R x i j

theorem tagRule (t : 3≤d) :
    extract (tag R x d a b 0) (tag R x d a b 1) (tag R x d a b 2)=
    num (outside R x d a b) := by
  rw [projected]
  · congr 1
    unfold outside tag
    apply propext
    constructor
    · rintro ⟨⟨i,j,m,n,h,l,p⟩,⟨u,v,y,z,s,w,q⟩,g⟩
      have e : i=0 := by
        apply Classical.byContradiction;intro e
        exact g ⟨i,j,by omega,by omega,h,l,p⟩
      have f : u=d := by
        apply Classical.byContradiction;intro e
        exact g ⟨u,v,by omega,by omega,s,w,q⟩
      subst i;subst u
      refine ⟨⟨_,h,l,p⟩,⟨_,s,w,q⟩,?_⟩
      rintro ⟨i,j,m,n,h,l,p⟩
      exact g ⟨i,j,by omega,by omega,h,l,p⟩
    rintro ⟨⟨i,m,n,p⟩,⟨j,h,l,q⟩,g⟩
    refine ⟨⟨_,_,by omega,by omega,m,n,p⟩,⟨_,_,by omega,by omega,h,l,q⟩,?_⟩
    rintro ⟨i,j,m,n,h,l,p⟩
    exact g ⟨i,j,by omega,by omega,h,l,p⟩
  rintro ⟨i,j,m,n,h,l,p⟩
  by_cases e : i≤d-2
  · exact .inl ⟨i,j,by omega,by omega,h,l,p⟩
  exact .inr ⟨i,j,by omega,by omega,h,l,p⟩

#print axioms tagRule
end Tags
end EndTrim
