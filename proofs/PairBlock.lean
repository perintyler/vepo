import PairErasure
namespace Envelope
namespace HistoryPairRetry
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

def answer (x c n L : Nat) := decide (n+HistoryPairRead.offset x c<L)

def block (e lo hi x c : Nat) :=
  (List.range' lo (hi-lo)).flatMap fun i => List.replicate (e+1) (HistoryPairRead.length x c i)

theorem blockLength : (block e lo hi x c).length=(hi-lo)*(e+1) := by
  suffices h : ∀ v : Word, (v.flatMap fun i =>
      List.replicate (e+1) (HistoryPairRead.length x c i)).length=v.length*(e+1) by
    simp only [block,h,List.length_range']
  intro v
  induction v with
  | nil => simp
  | cons i v ih => rw [List.flatMap_cons,List.length_append,List.length_replicate,
      ih,List.length_cons,Nat.succ_mul,Nat.add_comm]

theorem contains (p : lo≤j) (r : j<hi) :
    e<(block e lo hi x c).count (HistoryPairRead.length x c j) := by
  suffices h : ∀ v : Word, j∈v → e<(v.flatMap fun i =>
      List.replicate (e+1) (HistoryPairRead.length x c i)).count (HistoryPairRead.length x c j) by
    exact h _ (List.mem_range'.mpr ⟨j-lo,by omega,by omega⟩)
  intro v t
  induction v with
  | nil => simp at t
  | cons i v ih =>
    rw [List.flatMap_cons,List.count_append,List.count_replicate]
    rcases List.mem_cons.mp t with rfl|q
    · simp;omega
    have := ih q
    omega

theorem valid (l : hi≤2*C) (a : j∈block e lo hi x c) : 1≤j ∧ j≤2*C+1 := by
  obtain ⟨i,p,t⟩ := List.mem_flatMap.mp a
  obtain ⟨b,r,rfl⟩ := List.mem_range'.mp p
  have y := (List.mem_replicate.mp t).2
  unfold HistoryPairRead.length HistoryPairRead.offset at y
  split at y <;> omega

theorem code (h : Bound I H B) (u : UnitRows I H) (p : I x) (q : I y) (z : c≠x)
    (b : Best H [x,y] c n) (r : Recorded H B x y c C reply) (l : 1≤j) (t : j≤2*C+1) :
    reply j=HistoryPairRetry.answer x c n j := by
  apply Bool.eq_iff_iff.mpr
  rw [r _ l t,physical h u p q z b l,HistoryPairRetry.answer,decide_eq_true_eq]
  unfold Before HistoryPairRead.offset
  split <;> omega

#print axioms blockLength
#print axioms contains
#print axioms valid
#print axioms code
end HistoryPairRetry
end Envelope
