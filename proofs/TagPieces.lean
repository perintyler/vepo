import TagSplit
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

def block (p a : Nat) := pad (2-a) ++ strip p
def front (p q a b : Nat) := block p a ++ block q b ++ pad (a+b)
def back (r f : Nat) := pad f ++ (strip r ++ pad (2-f))

def piece (p : Nat) := pad 1 ++ bits p
def left (d p q : Nat) := piece p ++ piece q ++ pad (d-2)
def right (d r : Nat) := pad (d-1) ++ (bits r ++ pad 1)

def query (ms : Word) (d p q r : Nat) := left d p q ++ ms ++ right d r

theorem singleLaw : Emits (piece p) a w ↔ a≤1 ∧ Below w (block p a) := by
  rw [piece,splitLaw,block,belowSplit]
  constructor
  · rintro ⟨i,j,u,v,e,rfl,h,y⟩
    obtain ⟨rfl,g⟩ := runLaw.mp y
    simp at e
    subst i
    obtain ⟨m,rfl⟩ := zeroLaw.mp h
    exact ⟨m,_,_,rfl,selfBelow _,g⟩
  rintro ⟨h,u,v,rfl,z,t⟩
  exact ⟨_,0,_,_,rfl,rfl,zeroLaw.mpr ⟨h,onlyZero.mp z⟩,runLaw.mpr ⟨rfl,t⟩⟩

theorem lastLaw : Emits (bits r++pad 1) f w ↔
    f≤1 ∧ Below w (strip r++pad (2-f)) := by
  rw [splitLaw,belowSplit]
  constructor
  · rintro ⟨i,j,u,v,e,rfl,h,y⟩
    obtain ⟨rfl,g⟩ := runLaw.mp h
    simp at e
    subst j
    obtain ⟨m,rfl⟩ := zeroLaw.mp y
    exact ⟨m,_,_,rfl,g,selfBelow _⟩
  rintro ⟨h,u,v,rfl,z,t⟩
  exact ⟨0,_,_,_,Nat.zero_add _,rfl,runLaw.mpr ⟨rfl,z⟩,zeroLaw.mpr ⟨h,onlyZero.mp t⟩⟩

theorem frontSize (y : a≤1) (z : b≤1) :
    (front p q a b).length=2*p+2*q+4 := by
  simp only [front,block,List.length_append,(stripLaw _).1,pad,List.length_replicate]
  omega

theorem backSize (y : f≤1) : (back r f).length=2*r+2 := by
  simp only [back,List.length_append,(stripLaw _).1,pad,List.length_replicate]
  omega

#print axioms singleLaw
end Tags
end EndTrim
