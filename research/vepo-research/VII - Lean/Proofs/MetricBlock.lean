import MetricCriterion
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
open Edits
variable {V A C : Winners.Table} {k : Nat} {ds : List Cell}
namespace Width
variable {m r : Nat}

def block (ids : Word) (T : Winners.Table) (i k : Nat) :=
  uniqueCells ((ids.filter fun j => (T i j).isSome && (T j i).isSome).map fun j => (j,k))

theorem member : (j,c)∈block ids T i k ↔
    j∈ids ∧ (T i j).isSome=true ∧ (T j i).isSome=true ∧ c=k := by
  simp [block,uniqueMem];grind

def Enough (ids : Word) (B m : Nat) (T U : Winners.Table) :=
  ∀ i∈ids, ∀ k<B, (T i k).isSome≠(U i k).isSome → (block ids T i k).length≤m

theorem visibleReach (a : ∀ i∈ids, i<B) (p : Edits.Same ids (List.range B) T U)
    (v : i∈ids) (w : j∈ids) :
    (T i j).isSome=(U i j).isSome := by
  have t := (Edits.law.mp p).1 i j v w
  apply Bool.eq_iff_iff.mpr
  simpa [Reach,Duel.Data.row,Duel.Data.restrict,v,a _ w,Option.isSome_iff_exists] using t

theorem blockEq (a : ∀ i∈ids, i<B) (p : Edits.Same ids (List.range B) T U)
    (v : i∈ids) (k) : block ids T i k=block ids U i k := by
  have e : ids.filter (fun j => (T i j).isSome && (T j i).isSome) =
      ids.filter (fun j => (U i j).isSome && (U j i).isSome) := by
    apply List.filter_congr
    intro j w
    rw [visibleReach a p v w,visibleReach a p w v]
  unfold block
  rw [e]

theorem charge (h : Metric ids B T) (g : Metric ids B U)
    (p : Edits.Same ids (List.range B) T U) (v : i∈ids) (z : k<B)
    (e : (T i k).isSome≠(U i k).isSome) :
    (block ids T i k).length ≤ hamming ids (List.range B) T U := by
  apply (distinct _).length_le_of_subset
  rintro ⟨j,c⟩ a
  obtain ⟨w,r,s,rfl⟩ := member.mp a
  refine diffLaw.mpr ⟨⟨w,List.mem_range.mpr z⟩,?_⟩
  intro f
  have l := reachTogether h v w z r s
  rw [visibleReach h.inside p v w] at r
  rw [visibleReach h.inside p w v] at s
  exact e (l.trans ((congrArg Option.isSome f).trans (reachTogether g v w z r s).symm))

#print axioms charge
end Width
end Geometry
end Rewire
end Envelope
