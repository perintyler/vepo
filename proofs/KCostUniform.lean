import KCostLaw
namespace Envelope
namespace HistoryKCost
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso

open HistoryBinary

theorem uniformOne (a : Uniform w) (e : width w=d) :
    Equivalent (One w) (One (List.range d)) := by
  by_cases t : 2≤d
  · have m : Mixed w := mixedLaw.mp (by change 2≤width w;omega)
    have p := byRange t
    have h := e.trans (rangeWidth d).symm
    exact ⟨(HistoryIso.singleton p).mpr ((either m p h).mpr
      (.inr (normal (by rw [rangeWidth,List.length_range])))),
      (HistoryIso.singleton m).mpr ((either p m h.symm).mpr (.inr a))⟩
  exact ⟨trivialUnit (fun p => t ((rangeWidth d) ▸ (show 2≤width _ from mixedLaw.mpr p))),
    trivialUnit (fun p => t (e ▸ (show 2≤width w from mixedLaw.mpr p)))⟩

theorem uniformDecision {A : Transcript.Tree X Bool Bool} (a : Uniform w) (e : width w=d) :
    Decision k (One w) test A ↔ Decision k (One (List.range d)) test A := by
  have b := uniformOne a e
  have h : ∀ Q, Within k Q (One w) ↔ Within k Q (One (List.range d)) :=
    fun _ => ⟨fun u I H G B f s t x y r => b.1 I H G B s t x y (u I H G B f s t x y r),
      fun u I H G B f s t x y r => b.2 I H G B s t x y (u I H G B f s t x y r)⟩
  simp only [Decision,h]

theorem distinctDecision {A : Transcript.Tree X Bool Bool} (a : w.Nodup) :
    Decision k (One w) test A ↔ Decision k (One (List.range w.length)) test A := by
  have e : width w=w.length := Nat.le_antisymm (widthLe w)
    (a.length_le_of_subset (by simp [List.subset_def]))
  exact uniformDecision (normal e) e

#print axioms uniformOne
#print axioms uniformDecision
#print axioms distinctDecision
end HistoryKCost
end Envelope
