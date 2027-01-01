import LinkLaw
namespace Envelope
namespace HistoryBudget
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect

def direct (u v : Word) := HistorySolver.mixed u && (supplies u v && supplies v u)

theorem directEq (m : Mixed v) : direct u v=true ↔ Direct u v := by
  rw [direct,Bool.and_eq_true,mixedEq,Direct]
  apply and_congr_right
  intro p
  rw [Bool.and_eq_true,suppliesLaw m,suppliesLaw p]
  exact bothWays p m

def hit (T : List Word) (v : Word) := T.any fun u => direct u v

theorem hitLaw (m : Mixed v) : hit T v=true ↔ Supplied (listed T) v := by
  simp only [hit,List.any_eq_true,directEq m,Supplied,listed]

def holes (T S : List Word) := S.filter fun w => HistorySolver.mixed w && !(hit T w)

theorem holesLaw : w∈holes T S ↔ w∈S ∧ Mixed w ∧ ¬Supplied (listed T) w := by
  rw [holes,List.mem_filter,Bool.and_eq_true,mixedEq]
  refine and_congr Iff.rfl (and_congr_right fun m => ?_)
  rw [← hitLaw m]
  simp

#print axioms directEq
#print axioms hitLaw
#print axioms holesLaw
end HistoryBudget
end Envelope
