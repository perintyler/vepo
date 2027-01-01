import GuardedReuse
namespace Envelope
namespace Guarded
open Counts Winners Support
variable {H G : Row} {I : Nat → Prop} {w v s ids ls rs u xs ys : Word}
  {i j x n k B : Nat} {T U : Table}

variable {α β : Type} {q : Query}

/-- A single node asks for feasibility on the indicated columns and inequalities. -/
inductive Job (α : Type) where
  | done : α → Job α
  | ask : Word → System Nat → (Bool → Job α) → Job α

namespace Job
def eval (q : Query) : Job α → α
  | .done a => a
  | .ask s ps f => eval q (f (q s ps))

def calls (q : Query) : Job α → Nat
  | .done _ => 0
  | .ask s ps f => calls q (f (q s ps)) + 1

def bind : Job α → (α → Job β) → Job β
  | .done x,k => k x
  | .ask s ps f,k => .ask s ps (fun b => bind (f b) k)

theorem value (j : Job α) (f : α → Job β) :
    eval q (j.bind f) = eval q (f (eval q j)) := by
  induction j with
  | done => rfl
  | ask s ps g ih => exact ih (q s ps)

theorem total (j : Job α) (f : α → Job β) :
    calls q (j.bind f) = calls q j + calls q (f (eval q j)) := by
  induction j with
  | done => simp [bind,calls,eval]
  | ask s ps g ih =>
    rw [bind,calls,calls,eval,ih];omega

variable {cs : Rules}
def scan (cs : Rules) (s : Word) : Word → Job Word
  | [] => .done []
  | x::xs => .ask s (includeID x :: active cs s)
      (fun b => (scan cs s xs).bind fun v => .done (if b then x::v else v))

theorem scanValue : eval q (scan cs s w) = w.filter (test q cs s) := by
  induction w with
  | nil => rfl
  | cons x w ih => rw [scan,eval,value,ih,eval,List.filter_cons];rfl

theorem scanCalls : calls q (scan cs s w) = w.length := by
  induction w with
  | nil => rfl
  | cons x w ih => rw [scan,calls,total,ih,calls];rfl

def shrink (cs : Rules) : Nat → Word → Job Word
  | 0,s => .done s
  | k+1,s => (scan cs s s).bind (shrink cs k)

theorem shrinkValue : eval q (shrink cs n s) = peel (test q cs) n s := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih => rw [shrink,value,scanValue,ih,peel]

theorem shrinkCalls : calls q (shrink cs n s) ≤ n*s.length := by
  induction n generalizing s with
  | zero => simp [shrink,calls]
  | succ n ih =>
    rw [shrink,total,scanCalls,scanValue,Nat.succ_mul]
    have := Nat.le_trans ih (Nat.mul_le_mul_left n (List.length_filter_le (test q cs s) s))
    omega

def possibleJob (T : Table) (ids ls u : Word) (i : Nat) : Job Bool :=
  let s := choices T ids i
  (shrink (rules T ls u i) s.length s).bind fun v => .done (!v.isEmpty)

theorem possibleValue :
    eval q (possibleJob T ids ls u i) = possible q T ids ls u i := by
  simp only [possibleJob,value,shrinkValue,eval];rfl

theorem possibleCalls :
    calls q (possibleJob T ids ls u i) ≤ ids.length*ids.length := by
  have h : (choices T ids i).length ≤ ids.length := List.length_filter_le ..
  simp only [possibleJob,total,calls,Nat.add_zero]
  exact Nat.le_trans shrinkCalls (Nat.mul_le_mul h h)

#print axioms possibleValue
#print axioms possibleCalls
end Job

end Guarded
end Envelope
