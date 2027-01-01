import PairEquivalent
namespace Envelope
namespace Promise
open Transcript PairOracle
variable {m a b i j k : Nat} {α : Type} {P : Nat → Prop} {F : Nat → α}

def prune (d : α) : Nat → Tree Pair Bits α → Tree Pair Bits α
  | _, .stop x => .stop x
  | 0, .ask _ _ => .stop d
  | k+1, .ask q f => .ask q (fun r => prune d k (f r))

theorem pruned (d : α) (k : Nat) (t : Tree Pair Bits α) (f : Pair → Bits) :
    (trace f (prune d k t)).length ≤ k ∧
    ((trace f t).length ≤ k → readout f (prune d k t) = readout f t) := by
  induction t generalizing k with
  | stop => simp [prune,trace,readout]
  | ask q next ih =>
    cases k with
    | zero => simp [prune,trace]
    | succ k =>
      simpa [prune,trace,readout] using ih (f q) k

def points : List Pair → Word
  | [] => []
  | (i,j)::xs => i::j::points xs

theorem count (xs : List Pair) : (points xs).length=2*xs.length := by
  induction xs with
  | nil => rfl
  | cons q xs ih => simp [points,ih];omega

theorem silent (t : Tree Pair Bits α) (h : i ∉ points (trace (oracle m 0) t)) :
    readout (oracle m 0) t=readout (oracle m i) t := by
  apply stable
  rintro ⟨x,y⟩ v
  have g : i≠x ∧ i≠y := by
    generalize trace (oracle m 0) t=xs at *
    induction xs with
    | nil => simp at v
    | cons q xs ih =>
      simp only [points,List.mem_cons] at h v
      grind
  simp [oracle,bit,g.1,g.2];omega

#print axioms silent
end Promise
end Envelope
