import CycleAbsent
namespace Envelope
namespace HistoryAcyclic
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth
variable {on detour : Bool}

theorem triple : Winners Visible (loopRow 3) (loopRow 2) [0,0,1] := by
  intro F o
  by_cases h : F 0=F 1
  · apply unweighted (unitsLoop (by decide)) (unitsLoop (by decide)) o (by simp)
    simp [Mixed,h]
  have a : F 0<2 := o (F 0) (by simp)
  have b : F 1<2 := o (F 1) (by simp)
  rcases (show F 0=0 ∧ F 1=1 ∨ F 0=1 ∧ F 1=0 by omega) with ⟨u,v⟩|⟨u,v⟩
  · simpa only [List.map,u,v] using commonPick pick2 pick3
  simpa only [List.map,u,v] using commonPick pick4 pick5

theorem blind (l : d≤1) : Limited d 1 Visible (loopRow 3) (loopRow 2) [0,0,1] := by
  intro E _ s r n f F _ o
  refine ⟨HistoryDirect.maximaEq o ?_,equalPicks s r n (fun _ => triple),?_⟩
  · intro x y _ q _
    exact ⟨Leaves.pass s (fun _ _ a b _ => complete _ a b) q,
      Leaves.pass r (fun _ _ a b _ => complete _ a b) q⟩
  intro c
  exact iff_of_false (noMax s o (fun _ _ => complete _) f l)
    (noMax r o (fun _ _ => complete _) f l)

theorem obstruction (a : 2≤k) (t : Transfer d k m n skew pairTest)
    (u : Limited d m Visible (loopRow 3) (loopRow 2) [0,0,1]) : False := by
  have q := t _ _ _ _ (fit a) (box 3) (box 2) (unitsLoop (by decide)) (unitsLoop (by decide))
    (by intro w p; simp [skew,listed] at p; subst w; exact u)
    [0,1] (by simp [pairTest,listed])
  have z := HistoryZero.old (box 3) (box 2) (HistoryJoin.raise (Nat.zero_le _) q) id
    (fun _ _ _ _ e => e) (by simp [Over,Visible])
  exact Nat.zero_ne_one (Prune.uniquePick ((z.2.1 _).mp pick0) pick1)

theorem lowerRows (l : d≤1) (a : 2≤k) : ¬Transfer d k 1 1 skew pairTest :=
  fun t => obstruction a t (blind l)

#print axioms triple
#print axioms blind
#print axioms obstruction
#print axioms lowerRows
end HistoryAcyclic
end Envelope
