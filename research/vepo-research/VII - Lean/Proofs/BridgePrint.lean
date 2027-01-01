import BridgeDetect
namespace Envelope
namespace HistoryBridge
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on : Bool}

def exits (w : Word) (a b : Nat) (on : Bool) (x : Nat) :=
  CoverDAG.exits w b on x ++ if x=a then [(b,toll w)] else []

theorem exitsLaw (p : Mark w a b) (q : x∈w) :
    (c,n)∈exits w a b on x ↔ table w a b on x c n ∧ 0<n := by
  rw [exits,List.mem_append,CoverDAG.exitsLaw q,fork p]
  by_cases e : x=a
  · by_cases r : n=0
    · simp [r,e,toll]
    simp [e,Nat.pos_of_ne_zero r]
  simp [e]

def emit (w : Word) (a b : Nat) (on : Bool) : CoverDAG.Pairs :=
  w.eraseDups.flatMap fun x =>
    ((List.range (toll w)).map fun d =>
      (slot (CoverDAG.cap w) x d,slot (CoverDAG.cap w) x (d+1))) ++
    ((exits w a b on x).map fun (y,n) => (slot (CoverDAG.cap w) x (n-1),y))

theorem emitLaw (p : Mark w a b) : (i,j)∈emit w a b on ↔ graph w a b on i j := by
  simp only [emit,List.mem_flatMap,List.mem_eraseDups,List.mem_append,List.mem_map,
    List.mem_range,Prod.mk.injEq]
  constructor
  · rintro ⟨x,q,⟨d,l,rfl,rfl⟩|⟨⟨y,n⟩,t,rfl,rfl⟩⟩
    · exact .next q l
    obtain ⟨h,u⟩ := (exitsLaw p q).mp t
    exact .exit (by rwa [Nat.sub_add_cancel u])
  intro e
  cases e with
  | @next x d q l => exact ⟨x,q,.inl ⟨d,l,rfl,rfl⟩⟩
  | @exit x d y r =>
    have q := ((bound p on).row _ _ _ r).1
    exact ⟨x,q,.inr ⟨(j,d+1),(exitsLaw p q).mpr ⟨r,by omega⟩,rfl,rfl⟩⟩

def printed (w : Word) (a b : Nat) (on : Bool) : Graph :=
  fun i j => (i,j)∈emit w a b on

theorem printedEq (p : Mark w a b) (on : Bool) : printed w a b on=graph w a b on := by
  funext i j
  exact propext (emitLaw p)

theorem result (p : Mark w a b) (Q : Policy) :
    let X := printed w a b true
    let Y := printed w a b false
    let I := members w
    Box I X (ceiling w) ∧ Box I Y (ceiling w) ∧ DAG X ∧ DAG Y ∧
    CoverDAG.Deletes I X Y (CoverDAG.source w b) (center w) ∧
    Leaves.ReachEq I (Rewire.row I X) (Rewire.row I Y) ∧
    Reach (Rewire.row I Y) a b ∧
    ((∀ u, Q u → AtMost 0 I (Rewire.row I X) (Rewire.row I Y) u) ↔ ¬Supplied Q w) := by
  dsimp only
  rw [printedEq p,printedEq p]
  exact ⟨finite p true,finite p false,dag p true,dag p false,edge p,reach p,
    (visible p false p.1 p.2.1).mpr (.inr ⟨rfl,rfl⟩),detect p⟩

#print axioms exitsLaw
#print axioms emitLaw
#print axioms printedEq
#print axioms result
end HistoryBridge
end Envelope
