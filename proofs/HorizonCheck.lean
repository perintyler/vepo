import HorizonOrder
import RegimeOrder
namespace Envelope
namespace HistoryHorizon
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

def enough (d k : Nat) (T S : List Word) :=
  if 2≤k then
    if HistoryOld.active S then T.any fun w => HistorySolver.mixed w && decide (width w≤d+2)
    else true
  else true

theorem enoughLaw : enough d k T S=true ↔ Trigger d k (listed T) (listed S) := by
  unfold enough Trigger
  split
  · next l =>
    split
    · next a =>
      simp only [List.any_eq_true,Bool.and_eq_true,mixedEq,decide_eq_true_eq]
      exact ⟨fun q _ _ => q,fun t => t l (HistoryOld.activeLaw.mp a)⟩
    next a => exact iff_of_true rfl (fun _ r => False.elim (a (HistoryOld.activeLaw.mpr r)))
  next l => exact iff_of_true rfl (fun q => False.elim (l q))

def testZero (d k n : Nat) (T S : List Word) :=
  HistoryBudget.check k 0 n T S && enough d k T S

theorem decision :
    testZero d k n T S=true ↔ Transfer d k 0 n (listed T) (listed S) := by
  rw [testZero,Bool.and_eq_true,HistoryBudget.law,enoughLaw,zero]

theorem sharp (l : 2≤k) (a : Mixed w) :
    Transfer d k 0 0 (listed [w]) (listed [w]) ↔ width w≤d+2 := by
  rw [zero]
  constructor
  · intro t
    obtain ⟨u,p,_,z⟩ := t.2 l ⟨w,by simp [listed],a⟩
    rwa [List.mem_singleton.mp p] at z
  intro z
  exact ⟨fun _ _ _ _ _ _ _ _ _ q => q,fun _ _ => ⟨w,by simp [listed],a,z⟩⟩

theorem rescue :
    testZero 0 3 0 [[0,1,2]] [[0,1,2]]=false ∧
    testZero 0 3 0 [[0,1,2],[0,1]] [[0,1,2]]=true ∧
    testZero 0 3 0 [[0,1]] [[0,1,2]]=false := by
  decide +kernel

#print axioms enoughLaw
#print axioms decision
#print axioms sharp
#print axioms rescue
end HistoryHorizon
end Envelope
