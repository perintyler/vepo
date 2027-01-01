import UnknownRead
namespace Envelope
namespace HistoryReachFree
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {A D' : Nat → Nat → Prop}

def Link (I : Nat → Prop) (H : Row) (x y : Nat) := I x ∧ I y ∧ Picks H [x,y] y

def Generated (I : Nat → Prop) (H : Row) :=
  ∀ x y, I x → I y → (Reach H x y ↔ ∃ n, Route (Link I H) x y n)

theorem mapRoute (l : ∀ x y, A x y → D' x y) (p : Route A x y n) : Route D' x y n := by
  induction p with
  | self x => exact .self x
  | step a _ ih => exact .step (l _ _ a) ih

theorem carry (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (l : Covered d I H) (a : Sweep d B I H G) (r : Generated I H) (s : Generated I G)
    (p : I x) (q : I y) (m : Reach H x y) : Reach G x y := by
  obtain ⟨n,t⟩ := (r _ _ p q).mp m
  apply (s _ _ p q).mpr
  refine ⟨n,mapRoute ?_ t⟩
  rintro i j ⟨b,c,z,k,w⟩
  exact ⟨b,c,z,k,readAll h g u v l a b c w⟩

theorem rawKey (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (l : Covered d I H) (b : Covered d I G) (r : Generated I H) (s : Generated I G) :
    Seen I H G [0,1] ↔ Sweep d B I H G := by
  rw [HistoryUnknown.key h g u v l b]
  refine ⟨And.right,fun a => ⟨?_,a⟩⟩
  have a' : Sweep d B I G H := fun x y i j k l b c => (a x y i j k l b c).symm
  intro x y p q
  exact ⟨carry h g u v l a r s p q,carry g h v u b a' s r p q⟩

#print axioms mapRoute
#print axioms carry
#print axioms rawKey
end HistoryReachFree
end Envelope
