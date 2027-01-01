import AdaptiveHit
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

def trail : Plan → Nat → Bits → List Nat
  | .leaf, _, _ => []
  | .ask _ l r, k, v => k::(if v (3*k) then trail r (k+1+size l) v else trail l (k+1) v)

theorem trailAbove (p : Plan) (k : Nat) (v : Bits) :
    ∀ i∈trail p k v, k≤i := by
  induction p generalizing k with
  | leaf => simp [trail]
  | ask i l r a b =>
    intro n m
    rw [trail,List.mem_cons] at m
    rcases m with e|e
    · omega
    split at e
    · have := b _ _ e; omega
    have := a _ _ e; omega

theorem uniqueTrail (p : Plan) (k : Nat) (v : Bits) : (trail p k v).Nodup := by
  induction p generalizing k with
  | leaf => simp [trail]
  | ask i l r a b =>
    rw [trail,List.nodup_cons]
    split
    · exact ⟨fun m => by have := trailAbove r _ _ _ m;omega,b _⟩
    exact ⟨fun m => by have := trailAbove l _ _ _ m;omega,a _⟩

theorem trailKeep (p : Plan) (h : i<3*k) (b : Bool) (v : Bits) :
    trail p k (setAt v i b)=trail p k v := by
  induction p generalizing k with
  | leaf => rfl
  | ask j l r a c =>
    rw [trail,trail,a (by omega),c (by omega)]
    simp [setAt,show 3*k≠i by omega]

theorem deepest (p : Plan) (k : Nat) : ∃ v, (trail p k v).length=depth p := by
  induction p generalizing k with
  | leaf => exact ⟨base,rfl⟩
  | ask i l r a b =>
    by_cases h : depth r≤depth l
    · obtain ⟨v,m⟩ := a (k+1)
      refine ⟨setAt v (3*k) false,?_⟩
      simp [trail,setAt,trailKeep l (show 3*k<3*(k+1) by omega),m,depth,Nat.max_eq_left h]
    obtain ⟨v,m⟩ := b (k+1+size l)
    refine ⟨setAt v (3*k) true,?_⟩
    simp [trail,setAt,trailKeep r (show 3*k<3*(k+1+size l) by omega),m,depth,
      Nat.max_eq_right (show depth l≤depth r by omega)]

theorem reachable (p : Plan) (m : k≤j) (h : j<k+size p) : ∃ v, j∈trail p k v := by
  induction p generalizing k with
  | leaf => simp [size,queries] at h;omega
  | ask i l r a b =>
    rw [fork] at h
    by_cases e : j=k
    · exact ⟨base,by rw [trail];simp [e]⟩
    by_cases d : j<k+1+size l
    · obtain ⟨v,q⟩ := a (k:=k+1) (by omega) d
      refine ⟨setAt v (3*k) false,?_⟩
      simp [trail,setAt,trailKeep l (show 3*k<3*(k+1) by omega),q]
    obtain ⟨v,q⟩ := b (k:=k+1+size l) (by omega) (by omega)
    refine ⟨setAt v (3*k) true,?_⟩
    simp [trail,setAt,trailKeep r (show 3*k<3*(k+1+size l) by omega),q]

#print axioms reachable
end Sharp
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
