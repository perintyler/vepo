import RewardVisits
import CutVolume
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
namespace LeafCount
open Sharp SupportGap Triples.Rewards
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

def Fresh : Plan → Prop
  | .leaf => True
  | .ask i l r => i∉queries l ++ queries r ∧ Fresh l ∧ Fresh r

theorem routeFresh (a : Fresh p) (v : Bits) : (route v p).Nodup := by
  induction p with
  | leaf => exact List.nodup_nil
  | ask i l r u w =>
    rw [route,List.nodup_cons]
    split
    · exact ⟨fun m => a.1 (List.mem_append_right _ (withinQueries _ _ m)),w a.2.2⟩
    exact ⟨fun m => a.1 (List.mem_append_left _ (withinQueries _ _ m)),u a.2.1⟩

theorem localMask (a : Easy f) (q : Fresh p) (v : Bits) :
    Strong (mask (route v p) v f) p := by
  induction p generalizing f with
  | leaf =>
    have e : mask [] v f=f := by funext x;simp [mask]
    rw [route,e]
    exact a
  | ask i l r u w =>
    rw [Strong,route]
    have z := on (i:=i) (route v l) v f (fun h =>
      q.1 (List.mem_append_left _ (withinQueries _ _ h)))
    have y := on (i:=i) (route v r) v f (fun h =>
      q.1 (List.mem_append_right _ (withinQueries _ _ h)))
    cases e : v i
    · rw [e] at z
      simp only [Bool.false_eq_true,ite_false,z,off _ _ _ (show true≠v i by simp [e])]
      exact ⟨u (pin a _ _) q.2.1,easyStrong (constant _) _⟩
    rw [e] at y
    simp only [ite_true,y,off _ _ _ (show false≠v i by simp [e])]
    exact ⟨easyStrong (constant _) _,w (pin a _ _) q.2.2⟩

#print axioms localMask
end LeafCount
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
