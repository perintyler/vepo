import BinaryGuard
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Alternating
variable {h m k : Nat}

def bonus (k : Nat) := if k=0 then 0 else 1

def source (z : Nat) : List Nat → Word
  | [] => runA z
  | k::ks => segment k (source z ks)

def positives (ks : List Nat) := (ks.map bonus).sum

theorem stepLimit (p : Limit w h) (k : Nat) : Limit (segment k w) (bonus k+h) := by
  cases k with
  | zero => exact (by simpa [bonus] using emptyRun p : Limit (b::w) (bonus 0+h))
  | succ k =>
    intro m
    cases m with
    | zero => simp [target,noneRight]
    | succ m =>
      rw [show segment (k+1) w=a::segment k w by simp [segment,runA,List.replicate_succ],
        target,same]
      have := between p k m
      simp only [bonus,Nat.succ_ne_zero,ite_false]
      omega

theorem limit (ks : List Nat) (z : Nat) : Limit (source z ks) (positives ks) := by
  induction ks with
  | nil => exact fun m => pad z m
  | cons k ks ih =>
    rw [source,positives,List.map_cons,List.sum_cons]
    exact stepLimit ih k

theorem extendRun (k : Nat) (w : Word) (m : Nat) :
    score w (target m)+1+bonus k≤score (segment k w) (target (m+1)) := by
  cases k with
  | zero =>
    change score w (target m)+1≤score (b::w) (a::b::target m)
    rw [← same b w (target m)]
    exact more _ ((List.Sublist.refl _).cons _)
  | succ k =>
    rw [show segment (k+1) w=a::segment k w by simp [segment,runA,List.replicate_succ],
      target,same]
    have p := mono (List.sublist_append_right (runA k) (b::w)) (b::target m)
    rw [same] at p
    change _≤score (segment k w) _ at p
    simp only [bonus,Nat.succ_ne_zero,ite_false]
    omega

theorem alternating (ks : List Nat) (z : Nat) :
    score (source z ks) (target ks.length)=ks.length+positives ks := by
  apply Nat.le_antisymm (limit ks z ks.length)
  induction ks with
  | nil => exact Nat.zero_le _
  | cons k ks ih =>
    have h := extendRun k (source z ks) ks.length
    rw [source,List.length_cons,show positives (k::ks)=bonus k+positives ks by simp [positives]]
    omega

#print axioms alternating
end Alternating
end Residual
end Alignment
end CutModel
