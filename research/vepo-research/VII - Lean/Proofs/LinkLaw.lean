import LinkOne
namespace Envelope
namespace HistoryDirect
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero

def Small (k : Nat) (P : Policy) := k<2 ∨ ∀ w, P w → ¬Mixed w

theorem binary (l : 2≤n) : Tests k 0 n Q P ↔ Small k P := by
  constructor
  · intro t
    apply (HistoryJoin.oneSource (Q:=Q) l).mp
    intro I H G B a h g r s q
    exact t _ _ _ _ a h g r s (fun _ p => HistoryJoin.raise (Nat.zero_le _) (q _ p))
  rintro (u|u)
  · exact trivialCap u
  intro I H G B _ h g r s _ w p E t b c _
  exact (HistoryShape.alone h g (u w p)).mpr (units r s) E t b c

def Criterion (k m n : Nat) (Q P : Policy) :=
  if m=0 then
    if n=0 then Check k Q P else if n=1 then Images k Q P else Small k P
  else if n=0 then HistoryOld.Check k Q P
  else if m=1 ∧ 2≤n then Small k P else Within k Q P

theorem law (k m n : Nat) (Q P : Policy) :
    Tests k m n Q P ↔ Criterion k m n Q P := by
  unfold Criterion
  by_cases a : m=0
  · subst m
    rw [ite_eq_left rfl]
    split
    · next e => subst n;exact zero
    split
    · next e => subst n;exact one
    exact binary (by omega)
  rw [ite_eq_right a]
  split
  · next e => subst n;exact HistoryOld.law (by omega)
  exact HistoryJoin.law (by omega) (by omega)

#print axioms binary
#print axioms law
end HistoryDirect
end Envelope
