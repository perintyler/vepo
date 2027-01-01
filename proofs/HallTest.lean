import HallMasks
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

theorem allMasks (d : is.Nodup) (P : List I → Prop) :
    (∀ js∈subsets is, P js) ↔ ∀ s : I → Prop, P (is.filter (fun i => decide (s i))) := by
  refine ⟨fun h s => h _ (realized is s),?_⟩
  intro h js m
  rw [← select d m]
  have k := h (fun i => i∈js)
  refine Eq.mp (congrArg P (List.filter_congr ?_)) k
  intro i _
  exact congrArg (@decide (i∈js)) (Subsingleton.elim _ _)

theorem demand (is : List I) (need : I → Int) (s : I → Prop) :
    add (is.filter (fun i => decide (s i))) need=mass is s need := by
  unfold mass
  induction is with
  | nil => rfl
  | cons i is ih => by_cases t : s i <;> simp [t,add,ih]

def test (is : List I) (r : I → X → Bool) (need : I → Int) (xs : List X) :=
  (subsets is).all (fun js => decide
    (add js need≤add xs (fun x => if js.any (fun j => r j x) then (1:Int) else 0)))

theorem testLaw (d : is.Nodup) (p : xs.Nodup) (r : I → X → Bool) :
    test is r need xs=true ↔ served is (fun i x => r i x=true) need xs := by
  rw [test,List.all_eq_true]
  simp only [decide_eq_true_eq]
  rw [allMasks d,hall d p]
  unfold ok supply
  simp only [demand,bit,List.any_eq_true,List.mem_filter,decide_eq_true_eq,touches,and_assoc]
  apply forall_congr'
  intro s
  apply Iff.of_eq
  congr 1
  apply addExt
  intro x _
  congr 1 <;> exact Subsingleton.elim _ _

#print axioms testLaw
end Hall
end Occupancy
