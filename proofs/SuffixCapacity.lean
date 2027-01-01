import SuffixInteractions
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

variable {c : Letter} {vs : List Nat} {n : Nat}

def choices (vs : List Nat) :=
  [vs.headD 0::vs,(vs.headD 0+1)::vs]

def profiles : Nat → List (List Nat)
  | 0 => [[0]]
  | n+1 => (profiles n).flatMap choices

theorem capacity (n : Nat) : (profiles n).length=2^n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    have k (xs : List (List Nat)) : (xs.flatMap choices).length=xs.length*2 := by
      induction xs with
      | nil => rfl
      | cons a l h =>
        rw [List.flatMap_cons,List.length_append,h,List.length_cons,Nat.succ_mul]
        simp [choices,Nat.add_comm]
    rw [profiles,k,ih,Nat.pow_succ]

theorem oneStep (c : Letter) (w t : Word) :
    score w (c::t)=score w t ∨ score w (c::t)=score w t+1 := by
  have a := more w ((List.Sublist.refl t).cons c)
  have b := cap w [c] t
  have d := fit w [c]
  change score w (c::t)≤_ at b
  change _≤1 at d
  omega

theorem fits (w t : Word) : table t w∈profiles t.length := by
  rw [runTable]
  induction t with
  | nil =>
    have e := fit w []
    simp only [List.length_nil] at e
    rw [cells,show score w []=0 by omega]
    exact List.mem_cons_self
  | cons c t ih =>
    rw [List.length_cons,profiles,List.mem_flatMap]
    refine ⟨_,ih,?_⟩
    simp only [choices,cells,front,List.mem_cons,List.not_mem_nil,or_false,
      List.cons.injEq,and_true]
    exact oneStep _ _ _

theorem noLetter (h : c∉w) : score w (c::t)=score w t := by
  apply Nat.le_antisymm _ (more w ((List.Sublist.refl t).cons c))
  obtain ⟨z,⟨a,b⟩,e⟩ := achieve w (c::t)
  rw [← e]
  rcases List.sublist_cons_iff.mp b with q|⟨l,rfl,_⟩
  · exact bound _ _ _ ⟨a,q⟩
  exact (h (a.subset List.mem_cons_self)).elim

#print axioms fits
end Residual
end Alignment
end CutModel
