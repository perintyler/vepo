import ArtifactOrdinary
namespace Envelope
namespace HistoryArtifact
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion
variable {on detour : Bool}

def number (r : Packet) := r.ids.length

def Refines (m n : Nat) (T S : List Word) (r : Option Packet) (k : Option Nat) :=
  r.map number=k ∧ ∀ p, r=some p → Valid m n (listed T) (listed S) p

def select (f : Word → Packet) (ws : List Word) := (ws.minOn? width).map f

theorem choose {ws : List Word} (f : Word → Packet) (e : ∀ w, number (f w)=width w)
    (h : ∀ w∈ws, Valid m n (listed T) (listed S) (f w)) :
    Refines m n T S (select f ws) ((ws.minOn? width).map width) := by
  unfold Refines select
  constructor
  · rw [Option.map_map,show number ∘ f=width from funext e]
  intro p t
  obtain ⟨w,l,rfl⟩ := Option.map_eq_some_iff.mp t
  exact h w (List.minOn?_mem l)

def basic (d : Bool) (S : List Word) : Option Packet :=
  if HistoryOld.active S then some (plain d) else none

theorem basicLaw (d : Bool) (h : HistoryZero.Active (listed S) →
    Valid m n (listed T) (listed S) (plain d)) :
    Refines m n T S (basic d S) (HistoryBudget.small S) := by
  unfold Refines basic HistoryBudget.small
  split
  · next e =>
      refine ⟨rfl,?_⟩
      intro p t
      obtain rfl := Option.some.inj t
      exact h (HistoryOld.activeLaw.mp e)
  exact ⟨rfl,by simp⟩

def zero (T S : List Word) :=
  if HistoryOld.active T then select bridge (HistoryBudget.holes T S) else basic false S

theorem zeroLaw : Refines 0 0 T S (zero T S) (HistoryBudget.raw T S) := by
  unfold zero HistoryBudget.raw
  split
  · exact choose bridge (fun _ => rfl) (fun _ h => directRaw h)
  next e => exact basicLaw false (inactive fun t => e (HistoryOld.activeLaw.mpr t))

#print axioms choose
#print axioms basicLaw
#print axioms zeroLaw
end HistoryArtifact
end Envelope
