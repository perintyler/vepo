import QueryTree
namespace Envelope
namespace Guarded
open Counts Winners Support
variable {H G : Row} {I : Nat → Prop} {w v s ids ls rs u xs ys : Word}
  {i j x n k B : Nat} {T U : Table}

namespace Job
open Duel Duel.Data
variable {q : Query} {candidates : Word}

def side (T U : Table) (ids ls rs : Word) : Word → Job Bool
  | [] => .done false
  | i::rest => (possibleJob (mix T U) ids (tags ls rs) [] (2*i+1)).bind
      (fun b => if b then .done true else side T U ids ls rs rest)

theorem sideValue :
    eval q (side T U ids ls rs candidates) =
      candidates.any (fun i => possible q (mix T U) ids (tags ls rs) [] (2*i+1)) := by
  induction candidates with
  | nil => rfl
  | cons i w ih =>
    rw [side,value,possibleValue,List.any_cons]
    split <;> simp_all [eval]

theorem sideCalls :
    calls q (side T U ids ls rs candidates) ≤ candidates.length*(ids.length*ids.length) := by
  induction candidates with
  | nil => simp [side,calls]
  | cons i w ih =>
    rw [side,total,List.length_cons,Nat.succ_mul w.length]
    have b := possibleCalls (q:=q) (T:=mix T U) (ids:=ids) (ls:=tags ls rs) (u:=[]) (i:=2*i+1)
    split
    · rw [calls];omega
    omega

def decision (ids ls rs : Word) (A B : Table) : Job Bool :=
  let T := restrict ls A
  let U := restrict rs B
  if (mismatch T U ids).isNone then
    (side T U ids ls rs ls).bind fun b =>
      if b then .done false else
        (side U T ids rs ls rs).bind fun c => .done (!c)
  else .done false

theorem decisionValue : eval q (decision ids ls rs T U) = Guarded.run q ids ls rs T U := by
  simp only [decision,Guarded.run,equivalent,winsAny]
  split
  · rename_i a
    rw [value,sideValue]
    split
    · rename_i b
      simp [a,b,eval]
    rename_i b
    rw [value,sideValue]
    simp [a,b,eval]
  rename_i a
  simp [eval,a]

theorem budget :
    calls q (decision ids ls rs T U) ≤ (ls.length+rs.length)*(ids.length*ids.length) := by
  rw [Nat.add_mul]
  simp only [decision]
  split
  · rw [total]
    apply Nat.add_le_add sideCalls
    split
    · exact Nat.zero_le _
    rw [total,calls,Nat.add_zero]
    exact sideCalls
  exact Nat.zero_le _

theorem decides (a : Correct q) : eval q (decision ids ls rs T U) = true ↔
    Substitutable (visible ids) (row ids ls T) (row ids rs U) := by
  rw [decisionValue,Guarded.runLaw a]

#print axioms budget
#print axioms decides
end Job

end Guarded
end Envelope
