import JoinScore
namespace Envelope
namespace HistoryJoin
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

variable {F D : Nat → Nat}

theorem swap (r : AtMost k I H G w) : AtMost k I G H w := by
  intro E l t s d f n o
  obtain ⟨a,b,c⟩ := r E l s t d f n o
  exact ⟨a.symm,fun _ => (b _).symm,fun _ => (c _).symm⟩

theorem recover (h : Bound I H B) (g : Bound I G B) (r : AtMost 2 I H G w)
    (j : Face w v) (m : Mixed v) (o : Over I (v.map F)) (q : Best H (v.map F) c n) :
    Best G (v.map F) c n := by
  obtain ⟨u,p,t⟩ := lower h g r j m o q
  obtain ⟨z,a,b⟩ := lower g h (swap r) j m o p
  have := (unique q a).2
  exact (show u=n by omega) ▸ p

theorem complete (h : Bound I H B) (g : Bound I G B) (l : 2≤k) :
    AtMost k I H G w ↔ Seen I H G w := by
  refine ⟨fun r => ?_,fun r E a b c _ => r E a b c⟩
  have t := raise l r
  have u : HistoryBoth.SeenOne I H G w := raise (by decide : 1≤2) t
  by_cases m : Mixed w
  · apply HistoryShape.sound m
    refine ⟨HistoryBoth.reach h g m u,?_⟩
    intro v j z F o c n
    exact ⟨recover h g t j z o,recover g h (swap t) j z o⟩
  exact (HistoryShape.alone h g m).mpr ((HistoryBoth.alone h g m).mp u)

open Attached.Fork

theorem sharp (m : Mixed w) :
    AtMost k V short (Attached.twice short) w ↔ k<2 := by
  constructor
  · exact fun r => Nat.lt_of_not_ge fun l => HistoryBoth.changed m ((complete hb gb l).mp r)
  intro l
  exact raise (by omega : k≤1) (HistoryBoth.doubled (Q:=fun _ => True) w trivial)

#print axioms swap
#print axioms recover
#print axioms complete
#print axioms sharp
end HistoryJoin
end Envelope
