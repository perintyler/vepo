import PolicyPrior
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

namespace Many
open Sharp
variable {I : Type} {is : List I} {tail : I → List X} {accept : I → Y → Prop}
variable {f g c : Int} {estimate : List X → Z → Y}

namespace Tables
open Game
variable {choices : List Y} {obs : I → List X}

def endpoint (t : Int) := (3*t,(4:Int))
def answers (is : List I) (t : I → Int) :=
  (endpoint 0::is.map (fun i => endpoint (t i))).eraseDups

theorem endpoints (is : List I) (t : I → Int) :
    adequate is (fun i => quarter (t i)) (answers is t) := by
  intro y
  let l := (is.filter (fun i => decide (quarter (t i) y))).map t
  have e (i) (m : i∈is) (h : quarter (t i) y) : t i∈l :=
    List.mem_map.mpr ⟨i,List.mem_filter.mpr ⟨m,decide_eq_true h⟩,rfl⟩
  cases z : l.max? with
  | none =>
    refine ⟨endpoint 0,by simp [answers],?_⟩
    intro i m h
    have := e i m h
    rw [List.max?_eq_none_iff.mp z] at this
    contradiction
  | some u =>
    obtain ⟨a,b⟩ := List.max?_eq_some_iff.mp z
    obtain ⟨j,q,rfl⟩ := List.mem_map.mp a
    obtain ⟨w,k⟩ := List.mem_filter.mp q
    have h := of_decide_eq_true k
    refine ⟨endpoint (t j),List.mem_eraseDups.mpr
      (List.mem_cons_of_mem _ (List.mem_map.mpr ⟨j,w,rfl⟩)),?_⟩
    intro i m p
    have := b _ (e i m p)
    have v := Int.le_of_mul_le_mul_right (Int.le_trans h.2.1 p.2.2) h.1
    simp only [quarter,endpoint]
    omega

#print axioms endpoints
end Tables
end Many

end Stop
end Marginal
end Occupancy
