import OldCounter
namespace Envelope
namespace HistoryOld
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero

def active (S : List Word) := S.any HistorySolver.mixed
def missing (T S : List Word) := S.filter fun w =>
  HistorySolver.mixed w && !(T.any fun u => supplies u w)

theorem activeLaw : active S=true ↔ HistoryZero.Active (listed S) := by
  simp [active,List.any_eq_true,mixedEq,HistoryZero.Active,listed]

theorem missingLaw : w∈missing T S ↔ Gap (listed T) (listed S) w := by
  rw [missing,List.mem_filter,Bool.and_eq_true,mixedEq,Gap]
  unfold listed
  refine and_congr Iff.rfl (and_congr_right fun m => ?_)
  simp only [Bool.not_eq_true',← Bool.not_eq_true,List.any_eq_true,suppliesLaw m]

abbrev Reason := Bool × Word

def diagnose (T S : List Word) : Option Reason :=
  if active T then ((missing T S).minOn? width).map fun w => (false,w)
  else (S.find? HistorySolver.mixed).map fun w => (true,w)

def price (r : Reason) := if r.1 then 2 else width r.2

def good (k : Nat) (T S : List Word) :=
  (diagnose T S).all fun r => decide (k<price r)

theorem off (h : active T=false) : ¬HistoryZero.Active (listed T) :=
  fun t => Bool.false_ne_true (h.symm.trans (activeLaw.mpr t))

theorem small (t : Mixed w) (l : k<2) : k<width w :=
  Nat.lt_of_lt_of_le l (mixedLaw.mpr t)

#print axioms activeLaw
#print axioms missingLaw
#print axioms off
#print axioms small
end HistoryOld
end Envelope
