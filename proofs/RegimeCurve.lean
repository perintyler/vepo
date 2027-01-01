import RegimeImage
namespace Envelope
namespace HistoryBudget
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect

def old (T S : List Word) := (HistoryOld.diagnose T S).map HistoryOld.price
def full (T S : List Word) := (HistoryLeast.narrowest T S).map width

theorem oldLaw : passes k (old T S)=true ↔ HistoryOld.Check k (listed T) (listed S) := by
  rw [← HistoryOld.law (Nat.le_refl 1),← HistoryOld.goodLaw (Nat.le_refl 1)]
  unfold old passes HistoryOld.good
  cases HistoryOld.diagnose T S <;> rfl

theorem fullLaw : passes k (full T S)=true ↔ Within k (listed T) (listed S) := by
  unfold passes full
  cases a : HistoryLeast.narrowest T S with
  | none => exact iff_of_true rfl fun I H G B _ => (unrestricted.mp a) I H G B
  | some v =>
    rw [HistoryLeast.threshold a,Option.map_some,Option.all_some,decide_eq_true_eq]

def cutoff (m n : Nat) (T S : List Word) : Option Nat :=
  if m=0 then
    if n=0 then raw T S else if n=1 then images T S else small S
  else if n=0 then old T S
  else if m=1 ∧ 2≤n then small S else full T S

def check (k m n : Nat) (T S : List Word) := passes k (cutoff m n T S)

theorem law : check k m n T S=true ↔ Tests k m n (listed T) (listed S) := by
  rw [check,cutoff,HistoryDirect.law,Criterion]
  split
  · split
    · exact rawLaw
    split
    · exact imageLaw
    exact smallLaw
  split
  · exact oldLaw
  split
  · exact smallLaw
  exact fullLaw

theorem threshold (t : cutoff m n T S=some x) (k : Nat) :
    Tests k m n (listed T) (listed S) ↔ k<x := by
  rw [← law,check,t,passes,Option.all_some,decide_eq_true_eq]

theorem allCaps : cutoff m n T S=none ↔ ∀ k, Tests k m n (listed T) (listed S) := by
  constructor
  · intro t k
    rw [← law,check,t]
    rfl
  intro h
  cases t : cutoff m n T S with
  | none => rfl
  | some x => exact (Nat.lt_irrefl x ((threshold t x).mp (h x))).elim

#print axioms oldLaw
#print axioms fullLaw
#print axioms law
#print axioms threshold
#print axioms allCaps
end HistoryBudget
end Envelope
