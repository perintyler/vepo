import LossesGap
namespace Envelope
namespace HistoryLosses
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

theorem capacity {R : Dual} (s : w.Pairwise (· < ·)) (p : All C w R e d k)
    (l : e+d<k) : w.length≤2^(k-(e+d)) := by
  induction R generalizing k w with
  | stop y =>
    have r : w.length≤1 := by
      match w with
      | [] | [_] => simp
      | i::j::v =>
        have b : y=decide (i=i) := p i (by simp) i (by simp)
        have t : y=decide (i=j) := p i (by simp) j (by simp)
        have z := b.symm.trans t
        have a := (List.pairwise_cons.mp s).1 j (by simp)
        simp at z
        omega
    exact Nat.le_trans r (Nat.two_pow_pos _)
  | ask L step ih =>
    by_cases a : k≤e+d+1
    · rw [show k-(e+d)=1 by omega,Nat.pow_one]
      exact base s p a
    cases k with
    | zero => omega
    | succ k =>
      let y := fun i => bit i L
      have r : ∀ (f : Nat → Bool) (b : Bool), (∀ i, f i=true → bit i L=b) →
          (w.filter f).length≤2^(k-(e+d)) := by
        intro f b h
        apply ih (some b,some b) (s.filter _) _ (by omega)
        intro i u j v
        obtain ⟨i',z⟩ := List.mem_filter.mp u
        obtain ⟨j',t⟩ := List.mem_filter.mp v
        have x := (p i i' j j').2.1
        rw [h _ z,h _ t] at x
        exact x
      have b := r y true (fun _ i => i)
      have c := r (fun i => !y i) false (fun i z => by simpa [y] using z)
      rw [show k+1-(e+d)=(k-(e+d))+1 by omega,Nat.pow_succ]
      have := HistoryPaired.counts y w
      omega

#print axioms capacity
end HistoryLosses
end Envelope
