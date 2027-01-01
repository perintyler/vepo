import TagPieces
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

theorem leftLaw (t : 4≤d) : Emits (left d p q) i w ↔
    ∃ a b l, a≤1 ∧ b≤1 ∧ a+b≤i ∧ i≤a+b+(d-2) ∧
      Below l (front p q a b) ∧ l++pad (2*d-i-4)=w := by
  rw [left,splitLaw]
  constructor
  · rintro ⟨s,j,m,v,e,rfl,g,o⟩
    obtain ⟨a,b,u,y,rfl,rfl,z,c⟩ := splitLaw.mp g
    obtain ⟨h,x⟩ := singleLaw.mp z
    obtain ⟨n,r⟩ := singleLaw.mp c
    obtain ⟨k,rfl⟩ := zeroLaw.mp o
    refine ⟨a,b,_,h,n,by omega,by omega,belowJoin (belowJoin x r) (selfBelow (pad (a+b))),?_⟩
    rw [List.append_assoc (u++y),padPlus,show a+b+(2*d-i-4)=2*(d-2)-j by omega]
  rintro ⟨a,b,l,h,n,s,k,g,rfl⟩
  obtain ⟨m,v,rfl,y,o⟩ := belowSplit.mp g
  obtain ⟨u,r,rfl,x,z⟩ := belowSplit.mp y
  rw [onlyZero.mp o,List.append_assoc (u++r),padPlus]
  exact ⟨_,i-(a+b),_,_,by omega,rfl,
    join (singleLaw.mpr ⟨h,x⟩) (singleLaw.mpr ⟨n,z⟩),
    zeroLaw.mpr ⟨by omega,congrArg pad (by omega)⟩⟩

#print axioms leftLaw
end Tags
end EndTrim
