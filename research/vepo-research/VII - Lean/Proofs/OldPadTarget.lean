import OldPadTest
namespace Envelope
namespace HistoryOldPadding
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistoryMany HistoryLine
variable {F f : Nat → Nat} {A C D : Word}

theorem filtered (h : Bound I H B) (g : Bound I G B) (r : UnitRows I H) (s : UnitRows I G)
    (o : Over I w) (off : Off I H G) (l : width w≤width u) (t : width u≤d+width w)
    (a : Limited d 1 I H G u) :
    ∀ i, Picks H (maxima H w) i ↔ Picks G (maxima G w) i := by
  have e := maximaEq o off
  by_cases m : 2≤(maxima H w).length
  · cases b : maxima H w with
    | nil => simp [b] at m
    | cons x v =>
      have p := o x (included (H:=H) (by rw [b];simp))
      have y : 0<v.length := by rw [b,List.length_cons] at m;omega
      let A := List.range' B (width u-width w)
      have n : A.Nodup := List.nodup_range' ..
      have z : Leaves.Late B (rail A x) := fun _ q => late _ q
      have c := HistoryOldPadding.compare h g o p l t a
      intro i
      rw [← b]
      exact (HistoryOldPadding.lift h r (Leaves.sep h z) (linked n) n late o b y).symm.trans
        ((c i).trans (HistoryOldPadding.lift g s (Leaves.sep g z) (linked n) n late o
          (e.symm.trans b) y))
  simp [Picks,← e,m]

theorem sourceWidth (m : Mixed w) (p : HistoryMutual.Supplies d u w) : width w≤width u := by
  rcases p.2 with ⟨a,F,q⟩|⟨v,a,l,q⟩
  · have z := HistoryAliases.imageMixed (mixedRatio m q (by simpa using a))
    exact supportLe (u:=u) ⟨_,.inl rfl,z,F,q⟩
  exact supportLe (generate m a (Nat.le_min.mp l).2 q)

theorem namedSupply (n : Named w f) (p : HistoryMutual.Supplies d u w) :
    HistoryMutual.Supplies d u (w.map f) :=
  HistoryUnarySolve.pushSupply p f (Nat.le_of_eq (widthOf n).symm)

theorem target (h : Bound I H B) (g : Bound I G B) (r : UnitRows I H) (s : UnitRows I G)
    (off : Off I H G) (m : Mixed w) (p : HistoryMutual.Supplies d u w)
    (t : Limited d 1 I H G u) : AtMost 0 I H G w := by
  apply HistoryZero.sufficient off _ m
  intro F a o
  have b := namedSupply a p
  have z : Mixed (w.map F) := mixedLaw.mp (by change 2≤width (w.map F);rw [widthOf a];exact mixedLaw.mpr m)
  refine ⟨maximaEq o off,?_,HistoryOldPadding.filtered h g r s o off (sourceWidth z b) b.1 t⟩
  rcases b.2 with y|y
  · exact HistoryAliases.raw h g o z t b.1 y
  exact HistoryPadding.filtered d I H G B u _ h g r s o z t b.1 y

#print axioms filtered
#print axioms sourceWidth
#print axioms namedSupply
#print axioms target
end HistoryOldPadding
end Envelope
