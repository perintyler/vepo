import FreshLeast
namespace Envelope
namespace HistoryFreshSolve
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

theorem deep (l : 2≤n) :
    HistoryMany.Unlimited d k n Q P ↔ HistoryDirect.Small k P := by
  refine ⟨?_,fun b => HistoryMany.freeOf ((HistoryDeep.law (m:=1) l).mpr b)⟩
  intro u
  by_cases a : k<2
  · exact .inl a
  let x := d+1
  have t : d<x := by unfold x;omega
  have h := u _ _ _ _ (fit (by omega)) (HistoryDeep.bound x x) (HistoryDeep.bound (x+1) x)
    (HistoryDeep.unit (by omega) (by omega)) (HistoryDeep.unit (by omega) (by omega))
  have r : ∀ w, Q w → HistoryMany.Free d Visible
      (HistoryDeep.fork x x) (HistoryDeep.fork (x+1) x) w := by
    intro w _ E q s r b F _ _
    have f := (s.2 0 2 x ⟨by simp [Visible],.inr ⟨rfl,rfl⟩⟩).2
    exact HistoryDeep.all q s r b f (HistoryDeep.far t t) (HistoryDeep.far (by omega) t)
      HistoryDeep.move HistoryDeep.move _
  exact .inr fun w p z => HistoryDeep.changed (by omega : x+x≠x+1+x) z l (h r w p)

theorem collapse (a : 1≤m) :
    Transfer d k m n Q P ↔ HistoryMany.Unlimited d k n Q P := by
  by_cases l : 2≤n
  · exact (HistoryDeep.law l).trans (deep l).symm
  exact HistoryOldPadding.collapse a (by omega)

theorem uniform : (∃ m, Transfer d k m n Q P) ↔ Transfer d k 1 n Q P :=
  ⟨fun ⟨_,t⟩ => (collapse (Nat.le_refl _)).mpr (HistoryMany.freeOf t),fun t => ⟨1,t⟩⟩

theorem universal (t : ¬Transfer d k 1 n Q P) :
    ∃ I H G B, Fits k I ∧ Bound I H B ∧ Bound I G B ∧ UnitRows I H ∧ UnitRows I G ∧
      (∀ u, Q u → HistoryMany.Free d I H G u) ∧ ¬(∀ w, P w → AtMost n I H G w) := by
  apply Classical.byContradiction
  intro z
  apply t
  apply (collapse (Nat.le_refl _)).mpr
  intro I H G B a h g r s b
  exact Classical.byContradiction fun p => z ⟨I,H,G,B,a,h,g,r,s,b,p⟩

#print axioms deep
#print axioms collapse
#print axioms uniform
#print axioms universal
end HistoryFreshSolve
end Envelope
