import UnaryCompact
namespace Envelope
namespace HistoryMany
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

def Free (d : Nat) (I : Nat → Prop) (H G : Row) (w : Word) :=
  ∀ E, Legal I E → Separate I H E → Separate I G E →
    Fits d E.fresh → ∀ f, Named w f → Over (Leaves.Vis I E) (w.map f) →
      Same (Path E H) (Path E G) (w.map f)

def Unlimited (d k n : Nat) (Q P : Policy) :=
  ∀ (I : Nat → Prop) H G B, Fits k I → Bound I H B → Bound I G B →
    UnitRows I H → UnitRows I G →
    (∀ w, Q w → Free d I H G w) → ∀ w, P w → AtMost n I H G w

theorem freeOf (p : Transfer d k m n Q P) : Unlimited d k n Q P :=
  fun I H G B a h g r s t => p I H G B a h g r s
    (fun _ b E z i j _ => t _ b E z i j)

theorem positive (l : 1≤m) (p : Transfer d k 1 n Q P) : Transfer d k m n Q P :=
  fun I H G B a h g r s t => p I H G B a h g r s
    (fun _ b => HistoryHorizon.lower l (t _ b))

theorem scores (z : ¬HistoryMutual.Raw u w) (l : 2≤u.length) :
    Scores (members w) (denseRow w true) (denseRow w false) u :=
  fun f o => HistoryMutual.off (fun _ t => o _ t) (fun r => z ⟨by omega,f,r⟩)

theorem raw (s : Separate (members w) (denseRow w true) E)
    (r : Separate (members w) (denseRow w false) E)
    (z : ¬HistoryMutual.Raw u w) :
    EqualPicks (Path E (denseRow w true)) (Path E (denseRow w false)) (u.map F) :=
  HistoryShape.equalPicks s r (scores z)

#print axioms freeOf
#print axioms positive
#print axioms scores
#print axioms raw
end HistoryMany
end Envelope
