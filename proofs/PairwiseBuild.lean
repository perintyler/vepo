import PairwiseSlope
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

def terms (f : Energy) (i : Nat) (us : List Nat) : List File :=
  us.map (fun j => ⟨i,j,fun a b => if a then (if b then mixed f i j base else 0) else 0⟩)

def build (f : Energy) : List Nat → List File
  | [] => [⟨0,0,fun _ _ => f base⟩]
  | i::is => ⟨i,i,fun b _ => if b then weight f i else 0⟩ ::
      (terms f i is ++ build f is)

theorem added (fs gs : List File) (x : Bits) :
    price (fs++gs) x=price fs x+price gs x := by
  induction fs with
  | nil => simp [price]
  | cons a fs ih => rw [List.cons_append,price,price,ih,Int.add_assoc]

theorem amount (f : Energy) (i : Nat) (us : List Nat) (x : Bits) :
    price (terms f i us) x=if x i then lin (fun j => mixed f i j base) us x else 0 := by
  induction us with
  | nil => simp [terms,price,lin]
  | cons j us ih =>
    simp only [terms,lin,List.map_cons,price,List.sum_cons] at ih ⊢
    rw [ih]
    split <;> simp

theorem construct (s : Supported vs f) (h : Static vs f)
    (us : List Nat) (p : us⊆vs) (n : us.Nodup) (x : Bits) :
    price (build f us) x=f (project us x) := by
  induction us with
  | nil => simp [build,price,show project [] x=base by rfl]
  | cons i is ih =>
    obtain ⟨q,e⟩ := List.nodup_cons.mp n
    have r : is⊆vs := fun _ m => p (List.mem_cons_of_mem _ m)
    have a : setAt (project is x) i false=project is x := by
      funext k;by_cases b : k=i <;> simp [setAt,project,b,q]
    have d := formula s h (p List.mem_cons_self) is r e x
    rw [marginal,a] at d
    rw [build,price,added,amount,ih r e,projectStep]
    cases x i <;> simp only [a,Bool.false_eq_true,ite_false,ite_true] <;> omega

def tables (vs : List Nat) (f : Energy) := build f vs.eraseDups

theorem compiled (s : Supported vs f) (h : Static vs f) : price (tables vs f)=f := by
  funext x
  rw [tables,construct s h _ (fun _ m => List.mem_eraseDups.mp m) (distinct _)]
  exact s _ _ (fun k m => by simp [project,m])

#print axioms compiled
end PairwiseCost
end Residual
end Alignment
end CutModel
