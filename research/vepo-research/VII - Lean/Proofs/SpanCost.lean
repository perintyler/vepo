import SpanKey
namespace Envelope
namespace HistorySpan
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

def Ceiling (C : Nat) (I : Nat → Prop) (H : Row) :=
  ∀ x c, I x → Reach H x c → Copies.dist H x c≤C

theorem existsBound (h : Bound I H B) : ∃ C, Ceiling C I H := by
  have v := fun x => Leaves.ceiling (Copies.dist H x) B
  let f := fun x => Classical.choose (v x)
  have a := fun x => Classical.choose_spec (v x)
  obtain ⟨C,b⟩ := Leaves.ceiling f B
  refine ⟨C,?_⟩
  rintro x c i ⟨n,q⟩
  exact Nat.le_of_lt (Nat.lt_trans (a x c (h.row x c n q).2) (b _ (h.visible _ i)))

theorem widen (l : i≤j) (p : Ceiling i I H) : Ceiling j I H :=
  fun x c a b => Nat.le_trans (p x c a b) l

theorem fixed (h : Bound I H B) (g : Bound I G B)
    (p : Ceiling C I H) (q : Ceiling C I G) (l : size C (width w)≤d) :
    Limited d m I H G w ↔ AtMost m I H G w := by
  by_cases a : 2≤m
  · exact (HistorySpan.law h g a l (gap (shallow p)) (gap (shallow q))).trans
      (HistoryJoin.complete h g a).symm
  rcases (show m=0 ∨ m=1 by omega) with rfl|rfl
  · exact pairZero h g (by unfold size at l;omega)
  exact pairOne h g (by unfold size at l;omega)

theorem localBound (h : Bound I H B) (g : Bound I G B) :
    ∃ C, ∀ w m d, size C (width w)≤d →
      (Limited d m I H G w ↔ AtMost m I H G w) := by
  obtain ⟨i,p⟩ := existsBound h
  obtain ⟨j,q⟩ := existsBound g
  exact ⟨max i j,fun _ _ _ l =>
    fixed h g (widen (Nat.le_max_left ..) p) (widen (Nat.le_max_right ..) q) l⟩

#print axioms existsBound
#print axioms widen
#print axioms fixed
#print axioms localBound
end HistorySpan
end Envelope
