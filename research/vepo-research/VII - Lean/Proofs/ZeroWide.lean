import ZeroContrast
namespace Envelope
namespace HistoryZero
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin

def Active (P : Policy) := ∃ w, P w ∧ Mixed w

def Needed (k : Nat) (Q P : Policy) := 2≤k → Active P → Active Q

theorem needed (t : Tests k m n Q P) : Needed k Q P := by
  rintro l ⟨w,p,z⟩
  apply Classical.byContradiction
  intro b
  have a := t _ _ _ _ (fit l) (bound true) (bound false) (unit true) (unit false)
  apply differs
  apply reach (bound true) (bound false) z
  apply raise (Nat.zero_le n)
  apply a _ w p
  intro v q E g r s _
  exact (HistoryShape.alone (bound true) (bound false) (fun e => b ⟨v,q,e⟩)).mpr
    (units (unit true) (unit false)) E g r s

theorem trivialCap (l : k<2) : Tests k m n Q P := by
  intro I H G B a h g r s _ w p E t b c _
  exact noPair (Q:=fun _ => False) (P:=P) l _ _ _ _ a h g r s
    (fun _ z => z.elim) w p E t b c

theorem observed (t : Needed k Q P) (l : 2≤k)
    (h : Bound I H B) (g : Bound I G B)
    (q : ∀ w, Q w → AtMost m I H G w) (p : P w) (z : Mixed w) : Off I H G := by
  obtain ⟨u,a,b⟩ := t l ⟨w,p,z⟩
  exact reach h g b (raise (Nat.zero_le _) (q _ a))

theorem law (gap : ∀ w, P w → Mixed w → k<width w) :
    Tests k m 0 Q P ↔ Needed k Q P := by
  refine ⟨needed,fun t => ?_⟩
  by_cases l : 2≤k
  · intro I H G B a h g r s q w p
    by_cases z : Mixed w
    · exact (wide h g a (gap w p z) z).mpr (observed t l h g q p z)
    exact (alone h g z).mpr (units r s)
  exact trivialCap (by omega)

#print axioms needed
#print axioms trivialCap
#print axioms observed
#print axioms law
end HistoryZero
end Envelope
