import PairPermutation
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

namespace Sharp
variable {tag : X → Option Y} {y z : Y}

variable [DecidableEq X]

def balanced (xs ys : List X) :=
  ∀ x∈xs, x∈ys → xs.count x=ys.count x

def overlap (xs ys : List X) := xs.filter (fun x => decide (x∈ys))
def privatePart (xs ys : List X) := xs.filter (fun x => !decide (x∈ys))
def classify (xs ys : List X) (y z : Y) (x : X) :=
  if x∈xs then if x∈ys then none else some y else some z

theorem shared (h : balanced xs ys) : (overlap xs ys).Perm (overlap ys xs) := by
  apply List.perm_iff_count.mpr
  intro x
  by_cases a : x∈xs ∧ x∈ys
  · unfold overlap
    rw [List.count_filter (by simp [a.2]),List.count_filter (by simp [a.1])]
    exact h x a.1 a.2
  have p : x∉overlap xs ys := by simpa [overlap] using a
  have q : x∉overlap ys xs := by simpa [overlap,and_comm] using p
  rw [List.count_eq_zero_of_not_mem p,List.count_eq_zero_of_not_mem q]

theorem decompose (h : balanced xs ys) (y z : Y) :
    let s := overlap xs ys
    let u := privatePart xs ys
    let v := privatePart ys xs
    let tag := classify xs ys y z
    (s++u).Perm xs ∧ (s++v).Perm ys ∧ (∀ x∈s, tag x=none) ∧
      (∀ x∈u, tag x=some y) ∧ (∀ x∈v, tag x=some z) := by
  intro s u v tag
  refine ⟨List.filter_append_perm (fun x => decide (x∈ys)) xs,
    ((shared h).append_right v).trans (List.filter_append_perm (fun x => decide (x∈xs)) ys),?_⟩
  simp only [s,u,v,tag,overlap,privatePart,List.mem_filter,decide_eq_true_eq,
    Bool.not_eq_true',decide_eq_false_iff_not]
  refine ⟨?_,?_,?_⟩ <;> rintro x ⟨l,r⟩ <;> simp [classify,l,r]

#print axioms decompose
end Sharp

end Stop
end Marginal
end Occupancy
