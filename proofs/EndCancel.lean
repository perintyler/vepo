import EndEquality
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

def middle := [true,false,true]
def family := explain middle 1 2 3
def words := outputs middle 1 2 3

theorem noLeft (w : Word) : ¬Both family 0 1 w := by
  rintro ⟨_,⟨k,v,e,p,_⟩,_⟩
  have z : k=2 := by omega
  subst k
  have h := (textLaw.mpr p)
  rw [show texts middle 2=[] by decide] at h
  contradiction

theorem zeros : Cross family 0 1 (pad 9) := by
  have h : Emits middle 1 (pad 5) := textLaw.mp (by decide)
  refine ⟨⟨0,2,by decide,by decide,1,_,rfl,h,rfl⟩,
    ⟨1,1,by decide,by decide,1,_,rfl,h,rfl⟩,?_⟩
  rintro ⟨i,j,u,v,k,w,e,p,_⟩
  have t := textLaw.mpr p
  have z : k=2 ∨ k=3 := by omega
  rcases z with rfl|rfl
  · rw [show texts middle 2=[] by decide] at t
    contradiction
  rw [show texts middle 3=[] by decide] at t
  contradiction

theorem cancellation :
    signed middle 0 1 3=hits words (Both family 0 1) ∧
    hits words (Cross family 0 1)≠0 ∧ ∃ w∈words, Point family w 1 2 := by
  have h : hits words (Both family 0 1)=0 := noHits.mpr fun x _ => noLeft x
  have e : signed middle 0 1 3=0 := by decide +kernel
  have u : hits words (Cross family 0 1)≠0 := fun p =>
    noHits.mp p (pad 9) (by decide) zeros
  refine ⟨e.trans h.symm,u,?_⟩
  apply Classical.byContradiction
  intro w
  have b := (weakest family words 0 1).mpr (fun x m q => w ⟨x,m,q⟩)
  rw [signedLaw] at e
  exact u (b.symm.trans e)

#print axioms cancellation
end EndTrim
