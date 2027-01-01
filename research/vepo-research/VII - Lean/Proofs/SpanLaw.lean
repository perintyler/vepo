import SpanTransfer
namespace Envelope
namespace HistorySpan
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

def Persistent (k m n : Nat) (Q P : Policy) :=
  ∃ I H G B, Fits k I ∧ Bound I H B ∧ Bound I G B ∧ UnitRows I H ∧ UnitRows I G ∧
    (∀ d w, Q w → Limited d m I H G w) ∧ ¬(∀ w, P w → AtMost n I H G w)

theorem persistent : Persistent k m n Q P ↔ ¬Tests k m n Q P := by
  constructor
  · rintro ⟨I,H,G,B,i,h,g,u,v,r,z⟩ t
    apply z
    apply t I H G B i h g u v
    obtain ⟨C,p⟩ := localBound h g
    exact fun w q => (p w m _ (Nat.le_refl _)).mp (r _ w q)
  intro z
  apply Classical.byContradiction
  intro a
  apply z
  intro I H G B i h g u v r
  exact Classical.byContradiction fun p =>
    a ⟨I,H,G,B,i,h,g,u,v,fun _ _ q => HistoryHorizon.restrict (r _ q),p⟩

theorem separation (l : 2≤k) (b : 2≤n) (p : Active P) :
    (∀ d, ¬Transfer d k n n P P) ∧ ¬Persistent k n n P P := by
  refine ⟨fun d t => ?_,fun a => persistent.mp a (fun _ _ _ _ _ _ _ _ _ r => r)⟩
  obtain ⟨w,q,z⟩ := p
  exact ((HistoryDeep.law b).mp t).elim (Nat.not_lt_of_ge l) (fun h => h _ q z)

#print axioms persistent
#print axioms separation
end HistorySpan
end Envelope
