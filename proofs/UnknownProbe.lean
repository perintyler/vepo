import DifferentLaw
namespace Envelope
namespace HistoryUnknown
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

theorem extract (h : Bound I H B) (u : UnitRows I H) (p : I x) (q : I y)
    (z : c≠x) (l : 1≤k) (v : Probe H B x y c k) : ∃ n, Best H [x,y] c n := by
  let w := List.range' (B+1) (k-1)
  have a : w.Nodup := List.nodup_range' ..
  have e : B∉w := fun t => by have := HistoryOldPadding.late _ t;omega
  have s : Separate I H (HistoryPairProbe.test B x y w) := (schedule h p q l).2.1
  obtain ⟨_,n,r,t⟩ := v
  have j := t _ _ (HistoryPairProbe.rival s p u a e)
  obtain ⟨i,m,o,g,rfl⟩ := HistoryPairCost.split r
  have b := (fromOld s p).mp o
  rcases HistoryPairProbe.route s p q a e b g with ⟨d,f,rfl⟩|⟨d,f,rfl⟩
  · refine ⟨i+d,pairSum b f,?_⟩
    intro c' m' v'
    have := t _ _ (HistoryPairProbe.raw s p v')
    unfold Before at *
    omega
  have r : i≠0 := fun l => z (u.zero _ _ (l ▸ b)).symm
  unfold Before w at j
  omega

theorem off (h : Bound I H B) (u : UnitRows I H) (p : I x) (q : I y)
    (z : c≠x) (l : 1≤k) :
    Probe H B x y c k ↔ ∃ n, Best H [x,y] c n ∧ HistoryPairRead.length x c n≤k := by
  have r : ∀ n, Best H [x,y] c n →
      (Probe H B x y c k ↔ HistoryPairRead.length x c n≤k) := by
    intro n a
    rw [physical h u p q z a l]
    unfold Before HistoryPairRead.length HistoryPairRead.offset
    split <;> omega
  constructor
  · intro v
    obtain ⟨n,b⟩ := extract h u p q z l v
    exact ⟨_,b,(r n b).mp v⟩
  rintro ⟨n,b,t⟩
  exact (r n b).mpr t

theorem baseline (h : Bound I H B) (u : UnitRows I H) (p : I x) (q : I y)
    (l : 1≤k) : Probe H B x y x k ↔ ∀ c, c≠x → ¬ Probe H B x y c k := by
  constructor
  · rintro ⟨_,_,b⟩ c z ⟨_,_,a⟩
    exact z (unique a b).1
  intro f
  have e : B∉List.range' (B+1) (k-1) := fun t => by
    have := HistoryOldPadding.late _ t;omega
  obtain ⟨c,n,b⟩ := attain (HistoryPairProbe.rival (schedule h p q l).2.1 p u
    (List.nodup_range' ..) e)
  have r : Probe H B x y c k := ⟨by simp,n,b⟩
  exact (show c=x from Classical.byContradiction fun t => f c t r) ▸ r

#print axioms extract
#print axioms off
#print axioms baseline
end HistoryUnknown
end Envelope
