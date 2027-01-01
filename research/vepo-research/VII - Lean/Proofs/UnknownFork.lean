import UnknownKey
namespace Envelope
namespace HistoryUnknown
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def apart : Row := fun x y n => Visible x ∧ x=y ∧ n=0

theorem independent :
    Bound Visible apart 3 ∧ UnitRows Visible apart ∧ Ceiling C Visible apart := by
  refine ⟨?_,?_,?_⟩
  · constructor <;> simp only [apart,Visible] <;> intros <;> omega
  · exact ⟨fun _ p => ⟨p,rfl,rfl⟩,fun _ _ a => a.2.1⟩
  rintro x c _ ⟨i,t⟩
  exact Nat.le_trans ((Copies.shortest ⟨i,t⟩).2 i t) (by unfold apart at t;omega)

theorem forkBox : Ceiling C Visible (HistoryDeep.fork C C) ∧
    Leaves.ReachEq Visible apart (HistoryDeep.fork C C) := by
  constructor
  · rintro x c _ ⟨i,t⟩
    apply Nat.le_trans ((Copies.shortest ⟨i,t⟩).2 i t)
    simp [HistoryDeep.fork] at t
    omega
  intro x y p q
  constructor
  · rintro ⟨i,_,h,rfl⟩
    exact ⟨0,p,.inl ⟨h.symm,rfl⟩⟩
  rintro ⟨i,_,⟨rfl,rfl⟩|⟨rfl,_⟩⟩
  · exact ⟨0,p,rfl,rfl⟩
  simp [Visible] at q

theorem noPrice (b : Best apart [x,y] c n) : x=y ∧ x=c := by
  obtain ⟨_,_,p,q,_⟩ := HistoryPairCost.split b.1
  exact ⟨p.2.1.trans q.2.1.symm,p.2.1⟩

theorem blind (l : 0<C) (t : d<2*C+2) :
    Sweep d 3 Visible apart (HistoryDeep.fork C C) := by
  intro x y p q
  obtain ⟨h,u,_⟩ := independent (C:=C)
  have v := HistoryDeep.unit l l
  apply (chainLaw h (HistoryDeep.bound ..) u v p q).mpr
  intro c n r
  constructor
  · intro b;exact False.elim (r.1 (noPrice b).2.symm)
  intro b
  by_cases z : x=y
  · subst y
    exact False.elim (r.1 (unique b (HistoryPairProbe.self v p)).1)
  have w : Best (HistoryDeep.fork C C) [x,y] 2 (C+C) := by
    unfold Visible at p q
    rcases (show (x=0 ∧ y=1) ∨ (x=1 ∧ y=0) by omega) with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
    · exact HistoryDeep.pair C C
    exact HistoryPairProbe.reverse (HistoryDeep.pair C C)
  obtain ⟨rfl,rfl⟩ := unique b w
  unfold Shows HistoryPairRead.length HistoryPairRead.offset at r
  unfold Visible at p
  split at r <;> omega

#print axioms independent
#print axioms forkBox
#print axioms noPrice
#print axioms blind
end HistoryUnknown
end Envelope
