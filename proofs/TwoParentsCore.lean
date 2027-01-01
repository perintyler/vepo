import ShortcutLaw
namespace Envelope
namespace HistoryTwoParents
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def Sparse (I : Nat → Prop) (r : Nat → Nat) (A : Nat → Nat → Prop) :=
  ∀ x y z, I x → A x y → A x z → r x+1<r y → r x+1<r z → y=z

theorem mono (l : Line I B r A) (p : I x) (t : Route A x y n) : r x+n≤r y := by
  induction t with
  | self => omega
  | step a _ ih =>
    have q := l.2.2.1 _ _ p a
    have := l.2.2.2.1 _ _ p q a
    have := ih q
    omega

theorem tight (l : Line I B r A) (s : Sparse I r A) (p : I x) (q : I y)
    (u : I z) (a : r x+1<r z) (b : r z+1=r y) (e : A x z) :
    Best (row I A) [x,y] y 2 := by
  have a' := l.2.2.2.2 _ _ u q b
  have path : row I A x y 2 := ⟨p,.step e (.step a' (.self _))⟩
  refine ⟨pairSum (i:=2) (j:=0) path ((Rewire.units ..).refl _ q),?_⟩
  intro c n v
  obtain ⟨i,j,h,g,rfl⟩ := HistoryPairCost.split v
  have m := mono l p h.2
  have n := mono l q g.2
  have j' : j=0 → y=c := fun t => (Rewire.units ..).zero _ _ (t ▸ g)
  have i' : i≠0 := by
    intro t
    have := (Rewire.units ..).zero _ _ (t ▸ h)
    subst c;omega
  have i'' : i≠1 := by
    rintro rfl
    cases h.2 with
    | step f w =>
      cases w
      have := s _ _ _ p e f a (by omega)
      subst c;omega
  unfold Before;omega

#print axioms mono
#print axioms tight
end HistoryTwoParents
end Envelope
