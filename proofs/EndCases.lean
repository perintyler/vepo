import EndSigned
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

theorem sharp : signed [] 0 0 2= -1 := by decide

theorem separate :
    amount [true,true] 1 2 2=amount [true,true] 2 1 2 ∧
    signed [true,true] 1 1 2=1 := by decide +kernel

theorem relaxed :
    signed [false] 0 0 2=1 ∧ signed [] 0 0 1=1 := by decide +kernel

theorem extraShift : signed [true,true,true] 1 1 3=1 := by decide +kernel

theorem strict (h : d<a+b+2) :
    signed ms a b d=hits (outputs ms (a+1) (b+1) d)
      (Cross (explain ms (a+1) (b+1) d) a b) := by
  rw [signedLaw,weakest]
  intro x _ p
  obtain ⟨k,v,e,_,_⟩ := p.1
  omega

#print axioms strict
end EndTrim
