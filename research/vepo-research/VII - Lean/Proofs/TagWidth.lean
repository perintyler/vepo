import TagDigit
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

theorem runCount (ms : Word) : (runs ms).length=2^ms.length := by
  induction ms with
  | nil => rfl
  | cons x ms ih => cases x <;> simp [runs,ih,Nat.pow_succ,Nat.mul_two]

def generate (ms : Word) (d i : Nat) :=
  (runs ms).map (fun z => pad (2*d-i) ++ z.2 ++ pad (2*d-(d-(i+z.1))))

theorem sourceBound (ms : Word) (d : Nat) :
    (outputs ms d d d).length≤(d+1)*2^ms.length := by
  have s : outputs ms d d d ⊆ (List.range (d+1)).flatMap (generate ms d) := by
    intro w h
    obtain ⟨i,j,m,_,k,v,e,y,rfl⟩ := padded.mp (textLaw.mp h)
    refine List.mem_flatMap.mpr ⟨i,List.mem_range.mpr (by omega),
      List.mem_map.mpr ⟨(k,v),EndTrim.runLaw.mpr y,?_⟩⟩
    simp [show d-(i+k)=j by omega]
  apply Nat.le_trans ((unique ..).length_le_of_subset s)
  conv => rhs; rw [←List.length_range (n:=d+1)]
  apply flatLimit
  intro i _
  simp [generate,runCount]

def width (ms : Word) (d : Nat) := ms.length+d.log2+5

theorem widthBound (ms : Word) (d : Nat) :
    12*(outputs ms d d d).length < (2:Nat)^(width ms d) := by
  have y : d+1≤2^(d.log2+1) := by
    by_cases e : d=0
    · subst d;decide
    exact (Nat.log2_lt e).mp (Nat.lt_succ_self _)
  have h := Nat.le_trans (sourceBound ms d) (Nat.mul_le_mul_right (2^ms.length) y)
  rw [← Nat.pow_add] at h
  have s : 0<(2:Nat)^(d.log2+1+ms.length) := Nat.pow_pos (by decide)
  rw [show width ms d=d.log2+1+ms.length+4 by unfold width;omega,Nat.pow_add]
  omega

#print axioms widthBound
end Tags
end EndTrim
