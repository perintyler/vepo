import BinaryAffine
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Alternating
variable {h m k : Nat}

variable {vs : List Nat} {f : Energy} {i j : Nat}

theorem binaryReal (h : Binary f) : Real f := by
  obtain ⟨cs,us,k,p⟩ := h
  exact ⟨_,_,k,p⟩

def half (f : Energy) (k : Int) (ls : Clause) : Energy :=
  fun x => (f x-k-count x ls)/2

def liftFile (vs : List Nat) (f : Energy) (k : Int) (ls : Clause) :=
  clauses (vs++ls.map Prod.fst) (half f k ls)

theorem gain (s : Supported vs f) (k : Int) (ls : Clause)
    (h : ∀ x, f x%2=(k+count x ls)%2) (x : Bits) :
    let cs := liftFile vs f k ls
    energy (target cs.length) (file cs ls) x =
      costShift (vs++ls.map Prod.fst) (half f k ls)-k+f x := by
  let us := vs++ls.map Prod.fst
  have e : f (project us x)=f x :=
    s _ _ (fun j m => by simp [project,us,m])
  have g : count (project us x) ls=count x ls := by
    apply congrArg List.sum
    apply List.map_congr_left
    intro l m
    have b : l.1∈us := List.mem_append_right _ (List.mem_map_of_mem m)
    simp [sat,project,b]
  have d : 2*half f k ls (project us x)=f x-k-count x ls := by
    rw [half,e,g]
    have := h x
    omega
  dsimp only [liftFile,costShift]
  rw [charge,correctLoss]
  unfold us at d
  omega

theorem binary (s : Supported vs f) (h : ParityFormula f) : Binary f := by
  obtain ⟨k,ls,p⟩ := h
  exact ⟨liftFile vs f k ls,ls,costShift (vs++ls.map Prod.fst) (half f k ls)-k,gain s k ls p⟩

theorem classification (s : Supported vs f) :
    (Real f ↔ EvenMixed vs f) ∧ (Real f ↔ ParityFormula f) ∧ (Real f ↔ Binary f) := by
  have a := fun p : Real f => affine s (anyMenu p vs)
  have b := fun p : ParityFormula f => binaryReal (binary s p)
  exact ⟨⟨fun p => anyMenu p vs,fun p => b (affine s p)⟩,⟨a,b⟩,⟨fun p => binary s (a p),binaryReal⟩⟩

#print axioms classification
end Alternating
end Residual
end Alignment
end CutModel
