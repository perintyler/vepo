import BinaryCost
import SuffixTerms
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Alternating
variable {h m k : Nat}

def gate (l : Lit) (cs : Formula) := cs.map (List.cons l)

theorem lossAdd (x : Bits) (cs ds : Formula) : loss x (cs++ds)=loss x cs+loss x ds := by
  simp [loss]

theorem gateLaw (l : Lit) (cs : Formula) (x : Bits) :
    loss x (gate l cs)=if x l.1=l.2 then 0 else loss x cs := by
  induction cs with
  | nil => simp [gate,loss]
  | cons c cs ih =>
    by_cases p : x l.1=l.2
    · simp only [gate,loss,List.map_cons,List.sum_cons,ite_eq_left p] at ih ⊢
      rw [ih]
      simp [count,sat,p]
    simp only [gate,loss,List.map_cons,List.sum_cons,ite_eq_right p] at ih ⊢
    rw [ih]
    simp [count,sat,p]
    rfl

theorem copies (x : Bits) (k : Nat) : loss x (List.replicate k [])=k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [List.replicate_succ]
    simp only [loss,List.map_cons,List.sum_cons] at ih ⊢
    rw [ih]
    simp [count,Nat.add_comm]

def encode : List Nat → (Bits → Nat) → Formula
  | [], f => List.replicate (f (fun _ => false)) []
  | i::is, f => gate (i,true) (encode is (fun x => f (setAt x i false))) ++
                 gate (i,false) (encode is (fun x => f (setAt x i true)))

theorem encoded (vs : List Nat) (f : Bits → Nat) (x : Bits) :
    loss x (encode vs f)=f (project vs x) := by
  induction vs generalizing f with
  | nil => exact copies _ _
  | cons i is ih =>
    rw [encode,lossAdd,gateLaw,gateLaw,ih,ih,projectStep]
    cases x i <;> simp

#print axioms encoded
end Alternating
end Residual
end Alignment
end CutModel
