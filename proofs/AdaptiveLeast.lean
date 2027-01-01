import AdaptiveDraw
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Adaptive

variable {us : List Nat} {p : Plan}

theorem afterPin (f : Energy) (D : SetList) (v : Bits) (i : Nat) (b : Bool) :
    residual (fix i b f) D v=residual f (i::D) (setAt v i b) := by
  funext x
  unfold residual fix
  apply congrArg f
  funext k
  by_cases h : k=i <;> simp [setAt,force,h]

theorem fixedTree (a : All f D) (m : ∀ i∈D, i∈us) : Within f us D.length := by
  induction D generalizing f with
  | nil =>
    have e : residual f [] base=f := by
      funext x
      have b : force [] base x=x := by funext i;simp [force]
      rw [residual,b]
    rw [List.length_nil,Within,← e]
    exact a _
  | cons i D ih =>
    rw [List.length_cons,Within]
    refine .inr ⟨i,m _ (by simp),?_⟩
    have h (b : Bool) : Within (fix i b f) us D.length := by
      refine ih (fun v => ?_) (fun j p => m j (by simp [p]))
      rw [afterPin]
      exact a _
    exact ⟨h _,h _⟩

def leastPlan (t : Word) (ss : List Site) (us : List Nat) :=
  (List.range (us.length+1)).findSome? (fun k => draw t us k ss)

theorem leastExists (a : All (energy t ss) us) :
    (leastPlan t ss us).isSome=true := by
  have h := drawLaw.mpr (fixedTree a (fun _ p => p))
  rw [Option.isSome_iff_ne_none,leastPlan,ne_eq,List.findSome?_eq_none_iff]
  exact fun q => Option.isSome_iff_ne_none.mp h (q us.length (by simp))

theorem total (t : Word) (ss : List Site) :
    (leastPlan t ss (ss.map Site.i)).isSome=true := leastExists allBits

theorem leastLaw (a : leastPlan t ss us=some p) :
    allowed us p ∧ Valid (energy t ss) p ∧ Best (energy t ss) (play t ss p) ∧
      ∀ q, allowed us q → Valid (energy t ss) q → depth p≤depth q := by
  obtain ⟨l,k,r,e,d,h⟩ := List.findSome?_eq_some_iff.mp a
  obtain ⟨m,b,c⟩ := drawValid d
  refine ⟨m,b,playLaw ((evaluateLaw p).mpr b),?_⟩
  intro q w g
  apply Classical.byContradiction
  intro u
  have f : depth q<k := by omega
  have i : k<us.length+1 := List.mem_range.mp (by rw [e];simp)
  have s : depth q∈List.range (us.length+1) := List.mem_range.mpr (by omega)
  rw [e,List.mem_append,List.mem_cons] at s
  have z : depth q∈l := by
    rcases s with v|v|v
    · exact v
    · omega
    have sorted : List.Pairwise (· < ·) (List.range (us.length+1)) := List.pairwise_lt_range
    rw [e,List.pairwise_append,List.pairwise_cons] at sorted
    have := sorted.2.1.1 _ v
    omega
  have y := drawLaw.mpr ((withinLaw ..).mpr ⟨q,w,g,Nat.le_refl _⟩)
  exact Option.isSome_iff_ne_none.mp y (h _ z)

#print axioms leastLaw
#print axioms total
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
