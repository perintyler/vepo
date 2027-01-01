import HorizonReach
namespace Envelope
namespace HistoryHorizon
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

theorem original (h : Bound I H B) (g : Bound I G B) (p : Limited d m I H G w) :
    Old I H G w := by
  intro f n o
  have a := Leaves.baseRoom I B
  exact (sameOld (Leaves.sep h a.late) (Leaves.sep g a.late) o).mp
    (p _ a.legal (Leaves.sep h a.late) (Leaves.sep g a.late)
      (fun _ t => False.elim t) ⟨[],Nat.zero_le _,fun _ t => False.elim t⟩
      f n (fun i t => .inl (o i t)))

theorem pairZero (h : Bound I H B) (g : Bound I G B) (l : width w≤d+2) :
    Limited d 0 I H G w ↔ AtMost 0 I H G w := by
  refine ⟨fun p => ?_,restrict⟩
  by_cases a : Mixed w
  · exact HistoryZero.sufficient (detect h g a l p) (original h g p) a
  apply (HistoryZero.alone h g a).mpr
  intro x t
  exact (original h g p (fun _ => x)
    (fun i u j v _ => Classical.byContradiction fun z => a ⟨i,u,j,v,z⟩)
    (by simp [Over,t])).2.1

theorem zero :
    Transfer d k 0 n Q P ↔ Tests k 0 n Q P ∧ Trigger d k Q P := by
  refine ⟨fun p => ⟨ordinary p,required p⟩,?_⟩
  rintro ⟨u,e⟩ I H G B a h g r s q w p
  by_cases j : k<2
  · exact trivialCap (m:=0) (Q:=fun _ => False) (P:=P) j _ _ _ _ a h g r s
      (fun _ t => t.elim) _ p
  by_cases z : Mixed w
  · obtain ⟨v,t,b,l⟩ := e (by omega) ⟨w,p,z⟩
    have y := detect h g b l (q v t)
    apply u _ _ _ _ a h g r s _ w p
    intro x c
    by_cases f : Mixed x
    · exact HistoryZero.sufficient y (original h g (q _ c)) f
    exact (HistoryZero.alone h g f).mpr (units r s)
  intro E l b c _
  exact (HistoryShape.alone h g z).mpr (units r s) E l b c

theorem lower (l : i≤m) (q : Limited d m I H G w) : Limited d i I H G w :=
  fun E a b c f => q E a b c (fun x t => Nat.le_trans (f x t) l)

theorem wideTarget (gap : ∀ w, P w → Mixed w → k<width w) :
    Transfer d k m 0 Q P ↔ Trigger d k Q P := by
  refine ⟨required,fun t => ?_⟩
  have e : HistoryZero.Needed k Q P := by
    intro a b
    obtain ⟨w,p,q,_⟩ := t a b
    exact ⟨w,p,q⟩
  have z : Transfer d k 0 0 Q P := zero.mpr ⟨(HistoryZero.law gap).mpr e,t⟩
  intro I H G B a h g r s q
  exact z I H G B a h g r s fun _ p => lower (Nat.zero_le _) (q _ p)

#print axioms original
#print axioms pairZero
#print axioms zero
#print axioms lower
#print axioms wideTarget
end HistoryHorizon
end Envelope
