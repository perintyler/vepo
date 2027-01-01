import FrontierFiber
namespace Envelope
namespace HistoryFrontierTags
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak HistoryTerminal HistoryFrontier Joint Shared
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {Y Z Err : Type} {a g j : Joint.History I B}
variable (P : Panel I B X Y Z)

def Bad (a : Joint.History I B) := ¬ (Tags P a → Substitutable I P.base.row a.row)

theorem badLaw : Bad P a ↔ Tags P a ∧ ¬Substitutable I P.base.row a.row := by
  simp [Bad]

def Earlier (j a : Joint.History I B) := HistoryFrontier.Improves j.row a.row

def Covers (L : List (Joint.History I B)) :=
  ∀ a, Minimal Earlier L (Bad P) a → ¬Marks P a

def Recognizes (L : List (Joint.History I B)) :=
  ∀ a∈L, SameKey P a ↔ Tags P a ∧ Substitutable I P.base.row a.row

variable {L : List (Joint.History I B)}

theorem law (m : ∀ a∈L, Bad P a → Earlier P.base a) :
    Recognizes P L ↔ Covers P L := by
  have c := criterion (L:=L) (r':=Earlier)
    (good:=fun a => Tags P a → Substitutable I P.base.row a.row)
    (pass:=fun a => Tags P a → Marks P a)
    (fun _ _ _ => HistoryFrontier.trans)
    (by
      intro a _ e t x _
      rw [← honors P (e t)]
      exact allPass P x)
    (by
      intro a _ j b _ n l u _
      have z := m j b n
      intro x i
      apply (HistoryFrontier.check P.base.bound j.bound (P.ok x)).mpr
      have e := (HistoryFrontier.check P.base.bound a.bound (P.ok x)).mp
        (u ((badLaw P).mp (by assumption)).1 x i)
      exact HistoryFrontier.between (word z) (word l) e)
  constructor
  · intro r a w h
    apply c.mp _ a w (fun _ => h)
    intro g u
    have := r g u
    rw [keyLaw] at this
    exact ⟨fun q t => (this.mp ⟨t,q t⟩).2,fun q t => (this.mpr ⟨t,q t⟩).2⟩
  intro v a b
  have q := c.mpr (fun g w h => v g w (h ((badLaw P).mp w.2.1).1)) a b
  rw [keyLaw]
  exact and_congr_right fun t =>
    ⟨fun k => q.mp (fun _ => k) t,fun k => q.mpr (fun _ => k) t⟩

#print axioms badLaw
#print axioms law
end HistoryFrontierTags
end Envelope
