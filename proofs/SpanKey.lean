import SpanCompare
namespace Envelope
namespace HistorySpan
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem swap (r : Limited d m I H G w) : Limited d m I G H w := by
  intro E a h g n l f b o
  obtain ⟨i,j,p⟩ := r E a g h n l f b o
  exact ⟨i.symm,fun _ => (j _).symm,fun _ => (p _).symm⟩

theorem recover (h : Bound I H B) (g : Bound I G B) (r : Limited d 2 I H G w)
    (e : size k (width w)≤d) (s : Gap k I H G w) (s' : Gap k I G H w)
    (j : Face w v) (m : Mixed v) (o : Over I (v.map F)) (q : Best H (v.map F) c n) :
    Best G (v.map F) c n := by
  have p := HistoryHorizon.recover (by unfold size at e;omega) h g
    (HistoryHorizon.lower (by decide) r) j m F o c
  have l : 2≤(v.map F).length := by
    rw [List.length_map]
    cases v with
    | nil => simp [Mixed] at m
    | cons a v =>
      cases v with
      | nil => simp [Mixed] at m
      | cons b v => simp
  obtain ⟨_,t,u⟩ := p.mp ⟨l,n,q⟩
  have i := forbid h g r e s j m o q u
  have a := forbid g h (HistorySpan.swap r) e s' j m o u q
  exact Nat.le_antisymm i a ▸ u

theorem law (h : Bound I H B) (g : Bound I G B) (l : 2≤m)
    (e : size k (width w)≤d) (s : Gap k I H G w) (s' : Gap k I G H w) :
    Limited d m I H G w ↔ Seen I H G w := by
  refine ⟨fun a => ?_,fun b E z p q _ _ => b E z p q⟩
  have t := HistoryHorizon.lower l a
  have u : HistoryBoth.SeenOne I H G w :=
    (pairOne h g (by unfold size at e;omega)).mp (HistoryHorizon.lower (by decide) t)
  by_cases b : Mixed w
  · apply HistoryShape.sound b
    refine ⟨HistoryBoth.reach h g b u,?_⟩
    intro v j z F o c n
    exact ⟨HistorySpan.recover h g t e s s' j z o,
      HistorySpan.recover g h (HistorySpan.swap t) e s' s j z o⟩
  exact (HistoryShape.alone h g b).mpr ((HistoryBoth.alone h g b).mp u)

#print axioms swap
#print axioms recover
#print axioms law
end HistorySpan
end Envelope
