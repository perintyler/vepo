import FrontierLaw
import Joint
namespace Envelope
namespace HistoryFrontierTags
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak HistoryTerminal HistoryFrontier Joint Shared
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {Y Z Err : Type} {a g j : Joint.History I B}

structure Panel (I : Nat → Prop) (B : Nat) (X Y Z : Type) where
  base : Joint.History I B
  ask : X → Request
  ok : ∀ x, ValidRequest I base.row (ask x)
  group : Y → Mask X
  status : Joint.History I B → Y → Status Z

variable (P : Panel I B X Y Z)

def passes (a : Joint.History I B) : Mask X :=
  fun x => Accept I B a.row (P.ask x)

theorem honors (s : Substitutable I a.row g.row) : passes P a=passes P g := by
  funext x
  apply propext
  rw [passes,passes,HistoryFrontier.check P.base.bound a.bound (P.ok x),
    HistoryFrontier.check P.base.bound g.bound (P.ok x)]
  obtain ⟨p,t,e,_⟩ := P.ok x
  have o : Over I ((P.ask x).head::(P.ask x).tail) := by
    intro y z
    rcases List.mem_cons.mp z with rfl|z
    · exact p
    exact t y z
  have l := List.length_pos_iff.mpr e
  have r := (Envelope.full a.bound g.bound a.diagonal g.diagonal).mp s _ o
    (by simp only [List.length_cons];omega)
  exact forall_congr' fun c => forall_congr' fun n => iff_congr Iff.rfl (r c n)

def contract : Joint.Contract I B X Y Z where
  passes := passes P
  respects := fun _ _ => honors P
  request := P.group
  status := P.status

theorem allPass (x : X) : passes P P.base x :=
  (HistoryFrontier.check P.base.bound P.base.bound (P.ok x)).mpr (fun _ _ => Iff.rfl)

#print axioms honors
#print axioms allPass
end HistoryFrontierTags
end Envelope
