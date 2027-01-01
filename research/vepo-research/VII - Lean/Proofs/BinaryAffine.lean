import BinaryParity
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Alternating
variable {h m k : Nat}

variable {vs : List Nat} {f : Energy} {i j : Nat}

def base : Bits := fun _ => false
def slopes (f : Energy) : List Nat → Clause
  | [] => []
  | i::is => if i∈is ∨ marginal f i base%2=0 then slopes f is else (i,true)::slopes f is

theorem running (s : Supported vs f) (h : EvenMixed vs f)
    (us : List Nat) (p : us⊆vs) (x : Bits) :
    f (project us x)%2=(f base+count x (slopes f us))%2 := by
  induction us with
  | nil => simp [slopes,count,show project [] x=base by rfl]
  | cons i is ih =>
    specialize ih (fun _ m => p (List.mem_cons_of_mem _ m))
    have m := p List.mem_cons_self
    by_cases g : i∈is
    · have e : project (i::is) x=project is x := by
        funext k
        by_cases b : k=i <;> simp [project,b,g]
      rw [slopes,ite_eq_left (Or.inl g),e]
      exact ih
    have a : setAt (project is x) i false=project is x := by
      funext k
      by_cases b : k=i <;> simp [setAt,project,b,g]
    have d := constantSlope s h m (project is x) base
    rw [marginal,a] at d
    have q : count x ((i,true)::slopes f is)=
        (if x i=true then 1 else 0)+count x (slopes f is) := rfl
    rw [projectStep,slopes]
    split
    · rename_i u
      have := u.resolve_left g
      cases x i
      · rw [a]; exact ih
      omega
    rename_i u
    rw [q]
    cases x i <;> simp only [a,Bool.false_eq_true,ite_false,ite_true] <;> omega

theorem affine (s : Supported vs f) (h : EvenMixed vs f) : ParityFormula f := by
  refine ⟨f base,slopes f vs,fun x => ?_⟩
  rw [← running s h _ (fun _ m => m),s (project vs x) x (fun k m => by simp [project,m])]

#print axioms affine
end Alternating
end Residual
end Alignment
end CutModel
