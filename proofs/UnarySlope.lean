import UnaryShape
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Unary
variable {vs : List Nat} {f g : Energy} {k : Int}

open Alternating

def weight (g : Energy) (i : Nat) := marginal g i base

def lin (d : Nat → Int) (vs : List Nat) (x : Bits) : Int :=
  (vs.map (fun i => if x i then d i else 0)).sum

def fitLine (g : Energy) (vs : List Nat) (x : Bits) :=
  g base+lin (weight g) vs.eraseDups x

theorem marginalEq (s : Supported vs g) (r : Flat vs g) {i : Nat} (m : i∈vs)
    (x : Bits) : marginal g i x=weight g i := by
  apply editAll (P:=fun _ => False) (vs:=vs) (f:=marginal g i) (x:=x) (y:=base)
  · intro a b h
    have e (z : Bool) : g (setAt a i z)=g (setAt b i z) :=
      s _ _ (fun k n => by simp [setAt,h k n])
    rw [marginal,marginal,e,e]
  · exact fun j n _ => noChange (r i m j n)
  exact fun _ _ p => p.elim

theorem linearize (s : Supported vs g) (r : Flat vs g) (x : Bits)
    (us : List Nat) (p : us⊆vs) (n : us.Nodup) :
    g (project us x)=g base+lin (weight g) us x := by
  induction us with
  | nil => simp [lin,show project [] x=base by rfl]
  | cons i is ih =>
    obtain ⟨q,e⟩ := List.nodup_cons.mp n
    specialize ih (fun _ m => p (List.mem_cons_of_mem _ m)) e
    have a : setAt (project is x) i false=project is x := by
      funext k; by_cases b : k=i <;> simp [setAt,project,b,q]
    have d := marginalEq s r (p List.mem_cons_self) (project is x)
    rw [marginal,a] at d
    rw [projectStep]
    simp only [lin,List.map_cons,List.sum_cons] at ih ⊢
    cases x i <;> simp only [a,Bool.false_eq_true,ite_false,ite_true] <;> omega

theorem recover (s : Supported vs g) (r : Flat vs g) (x : Bits) : fitLine g vs x=g x := by
  rw [fitLine,← linearize s r x _ (fun _ h => List.mem_eraseDups.mp h) (distinct _)]
  exact s _ _ (fun k m => by simp [project,m])

theorem locally (d : Nat → Int) (us : List Nat) (u : Int) :
    Supported us (fun x => u+lin d us x) := by
  intro x y h
  have e : lin d us x=lin d us y :=
    congrArg List.sum (List.map_congr_left (fun i m => by rw [h i m]))
  exact congrArg (fun a => u+a) e

#print axioms recover
end Unary
end Residual
end Alignment
end CutModel
