import TagLeft
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

theorem rightLaw (t : 2≤d) : Emits (right d r) j w ↔
    ∃ f m, f≤1 ∧ f≤j ∧ j≤f+(d-1) ∧ Below m (back r f) ∧ pad (2*d-j-2)++m=w := by
  rw [right,splitLaw]
  constructor
  · rintro ⟨s,f,u,y,e,rfl,g,o⟩
    obtain ⟨h,x⟩ := lastLaw.mp o
    obtain ⟨k,rfl⟩ := zeroLaw.mp g
    refine ⟨f,_,h,by omega,by omega,belowJoin (selfBelow (pad f)) x,?_⟩
    rw [←List.append_assoc,padPlus,show 2*d-j-2+f=2*(d-1)-s by omega]
  rintro ⟨f,m,h,n,k,g,rfl⟩
  obtain ⟨u,v,rfl,y,o⟩ := belowSplit.mp g
  rw [onlyZero.mp y,←List.append_assoc,padPlus]
  exact ⟨j-f,f,_,_,by omega,rfl,zeroLaw.mpr ⟨by omega,congrArg pad (by omega)⟩,
    lastLaw.mpr ⟨h,o⟩⟩

def old (w : Word) := pad 4 ++ w ++ pad 2
def core (d i j : Nat) (v : Word) := pad (2*d-i-4) ++ v ++ pad (2*d-j-2)

theorem recover (t : 4≤d) (h : i≤d) (y : j≤d) :
    old (core d i j v)=pad (2*d-i)++v++pad (2*d-j) := by
  rw [old,core,←List.append_assoc,←List.append_assoc,padPlus,List.append_assoc,padPlus,
    show 4+(2*d-i-4)=2*d-i by omega,show 2*d-j-2+2=2*d-j by omega]

theorem oldInj (h : old u=old v) : u=v := by simpa [old] using h

#print axioms rightLaw
end Tags
end EndTrim
