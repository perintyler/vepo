import FrontierTags
namespace Envelope
namespace HistoryFrontierTags
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak HistoryTerminal HistoryFrontier Joint Shared
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {Y Z Err : Type} {a g j : Joint.History I B}
variable (P : Panel I B X Y Z)
open Cache

abbrev Entry (L : List (Joint.History I B)) := {a // a∈L}
variable {L : List (Joint.History I B)}

def encodeEntry (x : Entry L) := Joint.code (contract P) x.val

def askEntry (x : Entry L) : Option Y → _root_.Sum Prop (Answer Z)
  | none => .inl (Tags P x.val ∧ Substitutable I P.base.row x.val.row)
  | some y => .inr (Joint.observe (contract P) x.val y)

def answerCode (k : Joint.Code X Y Z) : Option Y → _root_.Sum Prop (Answer Z)
  | none => .inl (Joint.code (contract P) P.base=k)
  | some y => .inr (Joint.unpack (contract P) k y)

def Replay (E : Type) (src : Cap (Entry L)) (dst : Cap (Joint.Code X Y Z)) :=
  ∀ t : List (Event (Entry L) E), Plan src [] t →
    Plan dst [] (t.map (encode (encodeEntry P))) ∧
    ∀ q, (t.map (encode (encodeEntry P))).map (value (answerCode P) q) =
      t.map (value (askEntry P) q)

theorem reusable {src : Cap (Entry L)} {dst : Cap (Joint.Code X Y Z)}
    (slots : src.entries ≤ dst.entries) (bytes : src.bytes ≤ dst.bytes)
    (size : ∀ x, dst.weight (encodeEntry P x) ≤ src.weight x) :
    Replay P Err src dst ↔ Recognizes P L := by
  constructor
  · intro h a v
    let x : Entry L := ⟨a,v⟩
    let t : List (Event (Entry L) Err) := [(.ok x,false)]
    have r : Plan src [] t := by
      apply Plan.step (post:=[])
      · exact True.intro
      · simp [Cache.Allowed]
      · simp [Cache.Fits]
      exact .stop
    have e := (h t r).2 none
    simp only [t,List.map_cons,List.map_nil,Cache.encode,value,answerCode,askEntry,
      List.cons.injEq,Except.ok.injEq,Sum.inl.injEq,and_true] at e
    exact Iff.of_eq e
  intro h t r
  refine ⟨simulate slots bytes size r,?_⟩
  intro q
  apply Cache.replay
  intro x i
  cases i with
  | none => exact congrArg Sum.inl (propext (h x.val x.property))
  | some y => exact congrArg Sum.inr (Joint.correct (contract P) x.val y)

theorem cacheLaw {src : Cap (Entry L)} {dst : Cap (Joint.Code X Y Z)}
    (slots : src.entries ≤ dst.entries) (bytes : src.bytes ≤ dst.bytes)
    (size : ∀ x, dst.weight (encodeEntry P x) ≤ src.weight x)
    (m : ∀ a∈L, Bad P a → Earlier P.base a) :
    Replay P Err src dst ↔ Covers P L :=
  (reusable P slots bytes size).trans (HistoryFrontierTags.law P m)

#print axioms reusable
#print axioms cacheLaw
end HistoryFrontierTags
end Envelope
