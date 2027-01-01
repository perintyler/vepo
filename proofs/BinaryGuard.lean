import SuffixStates
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Alternating
variable {h m k : Nat}

def a : Letter := none
def b : Letter := some 0

def target : Nat → Word
  | 0 => []
  | n+1 => a::b::target n

def runA (k : Nat) := List.replicate k a
def segment (k : Nat) (w : Word) := runA k ++ b::w

theorem same (c : Letter) (w t : Word) :
    score (c::w) (c::t)=score w t+1 := by
  simpa [Nat.add_comm] using expose [c] w t

theorem other {c d : Letter} (e : c≠d) (w t : Word) :
    score (c::w) (d::t)=max (score w (d::t)) (score (c::w) t) := by
  rw [score,push,ite_eq_right e,Nat.max_zero]

theorem noneRight (w : Word) : score w []=0 := Nat.eq_zero_of_le_zero (fit w [])

theorem pad (k m : Nat) : score (runA k) (target m)≤m := by
  induction m with
  | zero => simp [target,noneRight]
  | succ m ih =>
    have q := oneStep a (runA k) (b::target m)
    have d : b∉runA k := by simp [runA,b,a]
    rw [noLetter d] at q
    rw [target]
    omega

def Limit (w : Word) (h : Nat) := ∀ m, score w (target m)≤m+h

theorem between (p : Limit w h) (k m : Nat) :
    score (segment k w) (b::target m)≤m+h+1 := by
  induction k generalizing m with
  | zero =>
    change score (b::w) _≤_
    rw [same]
    exact Nat.add_le_add_right (p m) _
  | succ k ih =>
    rw [show segment (k+1) w=a::segment k w by simp [segment,runA,List.replicate_succ],
        other (by decide : a≠b)]
    apply Nat.max_le.mpr ⟨(ih m),?_⟩
    cases m with
    | zero => simp [target,noneRight]
    | succ m =>
      rw [target,same]
      have := ih m
      omega

theorem emptyRun (p : Limit w h) : Limit (b::w) h := by
  intro m
  cases m with
  | zero => simp [target,noneRight]
  | succ m =>
    rw [target,other (by decide : b≠a),same]
    exact Nat.max_le.mpr ⟨p (m+1),by have := p m;omega⟩

#print axioms between
end Alternating
end Residual
end Alignment
end CutModel
