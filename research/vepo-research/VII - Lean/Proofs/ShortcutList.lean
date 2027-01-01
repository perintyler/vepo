import EdgeCountLaw
namespace Envelope
namespace HistoryShortcuts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def gaps : Nat → List Pair
  | 0 => []
  | n+1 => gaps n ++ (List.range (n-1)).map (fun i => (i,n))

theorem gapMem : (i,j)∈gaps n ↔ i+1<j ∧ j<n := by
  induction n with
  | zero => simp [gaps]
  | succ n ih =>
    rw [gaps,List.mem_append,ih,List.mem_map]
    constructor
    · rintro (h|⟨a,t,s⟩)
      · omega
      cases s
      rw [List.mem_range] at t
      omega
    intro h
    by_cases z : j=n
    · exact .inr ⟨i,List.mem_range.mpr (by omega),by simp [z]⟩
    exact .inl (by omega)

theorem gapUnique (n : Nat) : (gaps n).Nodup := by
  induction n with
  | zero => simp [gaps]
  | succ n ih =>
    rw [gaps]
    apply List.pairwise_append.mpr
    refine ⟨ih,List.pairwise_map.mpr (List.nodup_range.imp (by simp)),?_⟩
    rintro ⟨i,j⟩ a _ b e
    obtain ⟨x,_,rfl⟩ := List.mem_map.mp b
    have := (gapMem.mp a).2
    cases e
    omega

theorem twice (n : Nat) : (gaps n).length*2=(n-1)*(n-2) := by
  induction n with
  | zero => decide
  | succ n ih =>
    rw [gaps,List.length_append,List.length_map,List.length_range,Nat.add_mul,ih]
    cases n with
    | zero => decide
    | succ n =>
      cases n with
      | zero => decide
      | succ n =>
        simp only [Nat.sub_zero,Nat.succ_sub_succ_eq_sub]
        rw [Nat.mul_comm (n+2),Nat.mul_add]

theorem countLaw (n : Nat) : (gaps n).length=(n-1)*(n-2)/2 := by
  have := twice n;omega

#print axioms gapMem
#print axioms gapUnique
#print axioms twice
#print axioms countLaw
end HistoryShortcuts
end Envelope
