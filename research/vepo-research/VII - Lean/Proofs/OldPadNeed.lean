import OldPadTarget
namespace Envelope
namespace HistoryOldPadding
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistoryMany HistoryLine
variable {F f : Nat → Nat} {A C D : Word}

def Criterion (d k : Nat) (Q P : Policy) :=
  Trigger d k Q P ∧
    ∀ w, P w → Mixed w → width w≤k → ∃ u, Q u ∧ HistoryMutual.Supplies d u w

theorem trigger (t : Unlimited d k n Q P) : Trigger d k Q P := by
  rintro l ⟨w,p,z⟩
  apply Classical.byContradiction
  intro b
  have a := t _ _ _ _ (fit l) (HistoryZero.bound true) (HistoryZero.bound false)
    (HistoryZero.unit true) (HistoryZero.unit false)
  apply differs
  apply HistoryZero.reach (HistoryZero.bound true) (HistoryZero.bound false) z
  apply HistoryJoin.raise (Nat.zero_le n)
  apply a _ w p
  intro v q E j e s f F r o
  by_cases y : Mixed v
  · have g := overCap (space (fit (Nat.le_refl 2)) f) o
    rw [widthOf r] at g
    exact (b ⟨v,q,y,g⟩).elim
  exact (HistoryShape.alone (HistoryZero.bound true) (HistoryZero.bound false) y).mpr
    (units (HistoryZero.unit true) (HistoryZero.unit false)) E j e s F r o

theorem necessary (t : Unlimited d k 0 Q P) : HistoryOldPadding.Criterion d k Q P := by
  refine ⟨HistoryOldPadding.trigger t,?_⟩
  intro w p m l
  obtain ⟨a,x,b,y,e⟩ := m
  have j : Mark w a b := ⟨x,y,e⟩
  apply Classical.byContradiction
  intro z
  have h := boxed w true
  have g := boxed w false
  have u := t _ _ _ _ (HistoryInterface.capLaw.mpr l) h g (unitsDense ..) (unitsDense ..)
    (fun _ q => HistoryMany.hidden (fun b => z ⟨_,q,b⟩)) w p
  have a := HistoryZero.old h g u id (fun _ _ _ _ d => d) (by simp [Over,members])
  rw [List.map_id] at a
  exact (HistoryMutual.change j).2 ((a.2.1 _).mp (HistoryMutual.change j).1)

#print axioms trigger
#print axioms necessary
end HistoryOldPadding
end Envelope
