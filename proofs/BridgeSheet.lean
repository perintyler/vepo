import BridgeTriangle
namespace Envelope
namespace HistoryBridge
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on : Bool}

open Classical in
noncomputable def sheet (w : Word) (a b : Nat) (on : Bool) : Winners.Table :=
  fun x c => if h : ∃ n, table w a b on x c n then some h.choose else none

theorem lookup (p : Mark w a b) : sheet w a b on x c=some n ↔ table w a b on x c n := by
  unfold sheet
  split
  · rename_i h
    exact ⟨fun e => Option.some.inj e ▸ h.choose_spec,fun t => congrArg some (functional p h.choose_spec t)⟩
  rename_i h
  exact ⟨fun e => by contradiction,fun r => (h ⟨n,r⟩).elim⟩

theorem data (p : Mark w a b) :
    Data w (CoverDAG.cap w) (sheet w a b on) = table w a b on := by
  funext x c n
  apply propext
  rw [Data,lookup p]
  exact ⟨fun t => t.2.2,fun r => ⟨((bound p on).row _ _ _ r).1,((bound p on).row _ _ _ r).2,r⟩⟩

theorem metric (p : Mark w a b) (on : Bool) :
    Metric w (CoverDAG.cap w) (sheet w a b on) := by
  have h := units w a b on
  refine ⟨(bound p on).visible,fun i t => (lookup p).mpr (h.refl i t),
    fun i _ j _ z => h.zero i j ((lookup p).mp z),?_⟩
  intro x _ y v i _ d n t r
  obtain ⟨k,e,l⟩ := triangle p v ((lookup p).mp t) ((lookup p).mp r)
  exact ⟨k,(lookup p).mpr e,l⟩

theorem anti (p : Mark w a b) (on : Bool) : Anti w (sheet w a b on) :=
  fun _ u _ v _ _ t r => order p u v ((lookup p).mp t) ((lookup p).mp r)

theorem size (p : Mark w a b) (on : Bool) : Limit w (CoverDAG.cap w) (toll w) (sheet w a b on) :=
  fun _ _ _ t => limit p (by rwa [data p] at t)

#print axioms lookup
#print axioms data
#print axioms metric
#print axioms anti
#print axioms size
end HistoryBridge
end Envelope
