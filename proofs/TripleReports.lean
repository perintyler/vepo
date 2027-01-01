import TripleGap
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

namespace Triple
open Transition

open Case

def shifted (xs : List Nat) (k : Nat) :=
  (xs.zipIdx k).map (fun z => (z.1,z.2,xs.count z.1))

theorem reports {us vs : List Nat} (h : ∀ x∈us, x∉vs) :
    report (us++vs)=report us++shifted vs us.length := by
  unfold report shifted
  rw [List.zipIdx_append,List.map_append]
  simp only [Nat.zero_add]
  congr 1
  · apply List.map_congr_left
    intro z m
    simp [List.count_append,List.count_eq_zero_of_not_mem (h _ (List.fst_mem_of_mem_zipIdx m))]
  apply List.map_congr_left
  intro z m
  have w : z.1∉us := fun t => h _ t (List.fst_mem_of_mem_zipIdx m)
  simp [List.count_append,List.count_eq_zero_of_not_mem w]

def records (i : Case) := shifted (rare i) 40

theorem split (i : Case) :
    report (words i)=report common++records i := by
  have d : ∀ x∈common, x∉rare i := by
    intro x m n
    have a := (between m).2
    rw [List.length_replicate] at a
    have b : x∈emit 10 (counts i) := by
      unfold rare at n
      split at n <;> simpa using n
    have := (between b).1
    omega
  rw [words,reports d]
  rfl

theorem mass (i : Case) : (report common++records i).length=60 := by
  rw [← split,reportLength,size]

#print axioms split
end Triple
end Many

end Stop
end Marginal
end Occupancy
