import LinkLaw
namespace Envelope
namespace HistoryHorizon
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

def Limited (d m : Nat) (I : Nat → Prop) (H G : Row) (w : Word) :=
  ∀ E, Legal I E → Separate I H E → Separate I G E → Prune.Narrow E m →
    Fits d E.fresh → ∀ f, Named w f → Over (Leaves.Vis I E) (w.map f) →
      Same (Path E H) (Path E G) (w.map f)

def Transfer (d k m n : Nat) (Q P : Policy) :=
  ∀ (I : Nat → Prop) H G B, Fits k I → Bound I H B → Bound I G B →
    UnitRows I H → UnitRows I G →
    (∀ w, Q w → Limited d m I H G w) → ∀ w, P w → AtMost n I H G w

def Trigger (d k : Nat) (Q P : Policy) :=
  2≤k → Active P → ∃ w, Q w ∧ Mixed w ∧ width w≤d+2

theorem restrict (p : AtMost m I H G w) : Limited d m I H G w :=
  fun E a b c e _ => p E a b c e

theorem ordinary (t : Transfer d k m n Q P) : Tests k m n Q P :=
  fun I H G B a h g r s q => t I H G B a h g r s fun _ p => restrict (q _ p)

theorem space (a : Fits k I) (b : Fits d E.fresh) : Fits (d+k) (Leaves.Vis I E) := by
  obtain ⟨u,l,o⟩ := a
  obtain ⟨v,t,p⟩ := b
  exact ⟨v++u,by simpa using Nat.add_le_add t l,fun i q =>
    List.mem_append.mpr (Or.symm (Or.imp (o i) (p i) q))⟩

theorem vacant (a : Fits k I) (l : d+k<width w) : Limited d m I H G w := by
  intro E _ _ _ _ f _ r s
  have t := overCap (space a f) s
  rw [widthOf r] at t
  omega

theorem required (t : Transfer d k m n Q P) : Trigger d k Q P := by
  rintro l ⟨w,p,z⟩
  apply Classical.byContradiction
  intro b
  have a := t _ _ _ _ (fit l) (HistoryZero.bound true) (HistoryZero.bound false)
    (HistoryZero.unit true) (HistoryZero.unit false)
  apply differs
  apply HistoryZero.reach (HistoryZero.bound true) (HistoryZero.bound false) z
  apply HistoryJoin.raise (Nat.zero_le n)
  apply a _ w p
  intro v q
  by_cases r : Mixed v
  · exact vacant (fit (Nat.le_refl 2)) (Nat.lt_of_not_ge (fun u => b ⟨v,q,r,u⟩))
  intro E g e s _ _
  exact (HistoryShape.alone (HistoryZero.bound true) (HistoryZero.bound false) r).mpr
    (units (HistoryZero.unit true) (HistoryZero.unit false)) E g e s

#print axioms restrict
#print axioms ordinary
#print axioms space
#print axioms vacant
#print axioms required
end HistoryHorizon
end Envelope
