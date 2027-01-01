import UnarySolve
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Unary
variable {vs : List Nat} {f g : Energy} {k : Int}

theorem three {p q r s u v : Int} (h : p+q-r-s=0) (a : mag p=u)
    (b : mag q=v) (c : mag r=u) (d : mag s=u) : v=u ∨ v=3*u := by
  unfold mag at a b c d
  split at a <;> split at b <;> split at c <;> split at d <;> omega

def spike (M : Nat) : Energy := fun x => if x 0 && x 1 then M else -(M : Int)
def missing (M : Nat) : Energy := fun x => if x 0 && x 1 then 0 else M

theorem binarySupport (v : Bool → Bool → Int) :
    Supported [0,1] (fun x => v (x 0) (x 1)) := by
  intro x y h
  simp only [h 0 (by simp),h 1 (by simp)]

theorem face {v : Bool → Bool → Int} (p : One (fun x => v (x 0) (x 1)) k)
    (h : v false true=v false false) (r : v true false=v false false) :
    v true true=v false false ∨ k+v true true=3*(k+v false false) := by
  obtain ⟨g,_,d,e⟩ := forward (binarySupport v) p
  let y := fun a b => corner 0 1 a b Alternating.base
  have z (a b) : mag (g (y a b))=k+v a b := e _
  have l := three (d 0 (by simp) 1 (by simp) Alternating.base) (z false false)
    (z true true) (by rw [z,h]) (by rw [z,r])
  omega

theorem forced {M : Nat} (m : 0<M) (p : One (spike M) k) : k=2*(M : Int) := by
  have a := face (v:=fun b c => if b && c then (M : Int) else -(M : Int)) p rfl rfl
  simp at a
  omega

theorem hit (M : Nat) : One (spike M) (2*(M : Int)) := by
  let d : Nat → Int := fun _ => 2*(M : Int)
  apply make d [0,1] (-(M : Int))
  intro x
  simp only [lin,List.map_cons,List.map_nil,List.sum_cons,List.sum_nil,d,mag,spike]
  cases x 0 <;> cases x 1 <;> simp <;> split <;> omega

theorem impossible {M : Nat} (m : 0<M) : ¬One (missing M) k := by
  intro p
  have a := face (v:=fun b c => if b && c then 0 else (M : Int)) p rfl rfl
  have n : 0≤k := by
    obtain ⟨c,z,ss,_,e⟩ := p
    specialize e (fun _ => true)
    unfold energy missing at e
    simp at e
    omega
  simp at a
  omega

#print axioms forced
#print axioms hit
#print axioms impossible
end Unary
end Residual
end Alignment
end CutModel
