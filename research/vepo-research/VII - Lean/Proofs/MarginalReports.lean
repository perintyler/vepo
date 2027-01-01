import MarginalLower
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

abbrev Record (X : Type) := X × Nat × Nat

variable [DecidableEq X]

def report (xs : List X) : List (Record X) :=
  xs.zipIdx.map (fun z => (z.1,z.2,xs.count z.1))

theorem reportLength (xs : List X) : (report xs).length=xs.length := by simp [report]

theorem splitReport (d : ∀ x∈xs, x∉ys) :
    ∃ rs, report (xs++ys)=report xs++rs ∧ rs.length=ys.length := by
  unfold report
  rw [List.zipIdx_append,List.map_append]
  refine ⟨_,congrArg (· ++ _) ?_,by simp⟩
  apply List.map_congr_left
  intro z m
  have u := d _ (List.fst_mem_of_mem_zipIdx m)
  simp [List.count_append,List.count_eq_zero_of_not_mem u]

theorem sampleLaw {seeds : List Z} {estimate : List (Record X) → Z → Int × Int}
    (d : ∀ x∈xs, x∉ys) (g : ∀ x∈xs, x∉zs)
    (h : 5*gain (xs++ys) b<3*gain (xs++zs) b) (e : ys.length=zs.length)
    (t : 0<xs.length+ys.length) (p : 0<seeds.length)
    (u : succeeds (report (xs++ys)) n seeds estimate (gain (xs++ys) b))
    (v : succeeds (report (xs++zs)) n seeds estimate (gain (xs++zs) b)) :
    xs.length+ys.length≤3*n*ys.length := by
  obtain ⟨us,l,w⟩ := splitReport d
  obtain ⟨vs,r,s⟩ := splitReport g
  rw [l] at u
  rw [r] at v
  have j := necessary h (w.trans (e.trans s.symm)) (by rw [reportLength,w];exact t) p u v
  rwa [reportLength,w] at j

#print axioms sampleLaw
end Marginal
end Occupancy
