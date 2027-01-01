import ReachFreeDetour
namespace Envelope
namespace HistoryReachFree
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {on : Bool}

theorem tie : Best (row sites (arc on)) [3,1] 0 2 := by
  have p : row sites (arc on) 3 0 1 := ⟨by simp [sites],.step (by simp [arc]) (.self _)⟩
  have q : row sites (arc on) 1 0 1 := ⟨by simp [sites],.step (by simp [arc]) (.self _)⟩
  refine ⟨pairSum (i:=1) (j:=1) p q,?_⟩
  intro c n t
  obtain ⟨i,j,r,s,rfl⟩ := HistoryPairCost.split t
  have l := descent s.2
  have m : i≠0 := fun z => by
    have := (Rewire.units ..).zero _ _ (z ▸ r)
    omega
  have b : j=0 → c=1 := fun z => ((Rewire.units ..).zero _ _ (z ▸ s)).symm
  have a : c=1 → i≠1 := by
    rintro rfl rfl
    cases r.2 with
    | step e g => cases g;simp [arc] at e
  unfold Before
  omega

theorem fixed (p : sites x) (q : sites y) :
    ∃ c n, ∀ on, Best (row sites (arc on)) [x,y] c n := by
  by_cases z : x=y
  · subst y
    exact ⟨x,0,fun _ => HistoryPairProbe.self (Rewire.units ..) p⟩
  unfold sites at p q
  rcases (show (x=3 ∧ y=1) ∨ (x=1 ∧ y=3) by omega) with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
  · exact ⟨0,2,fun _ => HistoryReachFree.tie⟩
  exact ⟨0,2,fun _ => HistoryPairProbe.reverse HistoryReachFree.tie⟩

theorem invisible : Sweep d 4 sites (row sites (arc true)) (row sites (arc false)) := by
  intro x y p q
  apply (chainLaw (Rewire.cut HistoryReachFree.box) (Rewire.cut HistoryReachFree.box)
    (Rewire.units ..) (Rewire.units ..) p q).mpr
  intro c n _
  obtain ⟨i,j,b⟩ := fixed p q
  constructor
  · intro t
    obtain ⟨rfl,rfl⟩ := unique t (b true)
    exact b false
  intro t
  obtain ⟨rfl,rfl⟩ := unique t (b false)
  exact b true

#print axioms tie
#print axioms fixed
#print axioms invisible
end HistoryReachFree
end Envelope
