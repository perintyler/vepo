import TripleSeek
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Triples
variable {k n : Nat} {us : List Nat} {g : Energy}

variable {es : Graph} {A B e : SetList}

def finish (t : Word) (ss : List Site) (us : SetList) (n : Nat) (D : SetList) :=
  let ls := layers t ss D
  Repair.seek (passes ls) us (n-D.length) D

def budget (t : Word) (ss : List Site) (us : SetList) (n : Nat) :=
  (candidates t ss us n).findSome? (finish t ss us n)

theorem success (h : budget t ss us n=some A) :
    A⊆us ∧ A.Nodup ∧ A.length≤n ∧ All (energy t ss) A := by
  obtain ⟨D,m,q⟩ := Adaptive.selected h
  obtain ⟨s,a,b,u⟩ := output m
  obtain ⟨e,w,d,z,p⟩ := Repair.good (Repair.mono _) s a q
  exact ⟨w,d,by omega,(layered u e).mp p⟩

theorem budgetLaw : (budget t ss us n).isSome=true ↔ Adaptive.Fixed (energy t ss) us n := by
  constructor
  · intro h
    obtain ⟨A,m⟩ := Option.isSome_iff_exists.mp h
    exact ⟨_,success m⟩
  rintro ⟨A,s,_,z,b⟩
  obtain ⟨D,m,u⟩ := candidate s z (fun v => (b v).1)
  obtain ⟨_,q,_,a⟩ := output m
  exact Repair.findSome m (Repair.enough (Repair.mono _) s ((layered a u).mpr b)
    u q (by omega))

def least (t : Word) (ss : List Site) (us : SetList) :=
  (List.range (us.length+1)).findSome? (budget t ss us)

theorem leastLaw (p : least t ss us=some A) :
    A⊆us ∧ A.Nodup ∧ All (energy t ss) A ∧
      ∀ B, B⊆us → All (energy t ss) B → A.length≤B.length := by
  obtain ⟨l,k,r,e,m,q⟩ := List.findSome?_eq_some_iff.mp p
  obtain ⟨s,d,b,a⟩ := success m
  refine ⟨s,d,a,fun B w z => ?_⟩
  apply Classical.byContradiction
  intro y
  have i : k<us.length+1 := List.mem_range.mp (by rw [e];simp)
  have n : B.length∈List.range (us.length+1) := List.mem_range.mpr (by omega)
  rw [e,List.mem_append,List.mem_cons] at n
  have h : B.length∈l := by
    rcases n with v|v|v
    · exact v
    · omega
    have sorted : List.Pairwise (· < ·) (List.range (us.length+1)) := List.pairwise_lt_range
    rw [e,List.pairwise_append,List.pairwise_cons] at sorted
    have := sorted.2.1.1 _ v
    omega
  exact Option.isSome_iff_ne_none.mp (budgetLaw.mpr (Adaptive.clean w z (Nat.le_refl _))) (q _ h)

theorem feasible : (least t ss us).isSome=true ↔ All (energy t ss) us := by
  constructor
  · intro h
    obtain ⟨A,m⟩ := Option.isSome_iff_exists.mp h
    exact fun v => Adaptive.enlarge (leastLaw m).1 ((leastLaw m).2.2.1 v)
  intro h
  exact Repair.findSome (List.mem_range.mpr (Nat.lt_succ_self us.length))
    (budgetLaw.mpr (Adaptive.clean (List.Subset.refl _) h (Nat.le_refl _)))

#print axioms budgetLaw
#print axioms leastLaw
#print axioms feasible
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
