import AdaptiveTrail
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

namespace Sharp
variable {g : Energy} {k j' : Nat} {p : Plan} {c : Int}

theorem trailLaw (a : Easy g)
    (h : Ready (residual (fun x => g x+bill p k x) D v)) :
    trail p k v ⊆ D.map (· / 3) := by
  induction p generalizing g k with
  | leaf => exact List.nil_subset _
  | ask i l r u w =>
    rw [trail,List.cons_subset]
    refine ⟨requiredHit a.1 _ _ _ _ h,?_⟩
    have e := nextReady h (3*k)
    rw [step] at e
    cases b : v (3*k)
    · rw [b] at e
      exact u (plus (pin a _ _) (negativePair ..)) e
    rw [b] at e
    exact w (plus (pin a _ _) (negativePair ..)) e

theorem mandatory (a : Easy g) (h : All (fun x => g x+bill p k x) D) :
    size p≤D.length := by
  have b : List.range' k (size p)⊆D.map (· / 3) := by
    intro j m
    obtain ⟨n,l,rfl⟩ := List.mem_range'.mp m
    obtain ⟨v,e⟩ := reachable (j:=k+1*n) (k:=k) p (by omega) (by omega)
    exact trailLaw a (h v) e
  simpa using (List.nodup_range' 1).length_le_of_subset b

theorem deep {us : List Nat} {n : Nat}
    (a : Easy g) (h : Within (fun x => g x+bill p k x) us n) :
    depth p≤n := by
  obtain ⟨v,w⟩ := deepest p k
  obtain ⟨q,m,u,b⟩ := (withinLaw ..).mp h
  obtain ⟨_,z,d⟩ := routeLaw u m v
  have e := (uniqueTrail p k v).length_le_of_subset (trailLaw a d)
  rw [w,List.length_map] at e
  omega

#print axioms deep
#print axioms mandatory
end Sharp
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
