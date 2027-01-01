import DeletionFailure
namespace Envelope
namespace HistoryArtifact
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion
variable {on detour : Bool}

structure Packet where
  ids : Word
  high : CoverDAG.Pairs
  low : CoverDAG.Pairs
  bound : Nat
  source : Nat
  dest : Nat
  deriving Repr

def graph (es : CoverDAG.Pairs) : Graph := fun i j => (i,j)∈es

def Valid (m n : Nat) (Q P : Policy) (r : Packet) :=
  let I := members r.ids
  let A := graph r.high
  let B := graph r.low
  r.ids.Nodup ∧ Box I A r.bound ∧ Box I B r.bound ∧ DAG A ∧ DAG B ∧
  CoverDAG.Deletes I A B r.source r.dest ∧ ¬Transfer m n Q P I A B

def mark (w : Word) (i : Nat) := w.eraseDups[i]?.getD 0

theorem marks (h : Mixed w) : Mark w (mark w 0) (mark w 1) := by
  have l : 2≤w.eraseDups.length := mixedLaw.mpr h
  have a : 0<w.eraseDups.length := by omega
  have b : 1<w.eraseDups.length := by omega
  simp only [mark,List.getElem?_eq_getElem a,List.getElem?_eq_getElem b,Option.getD_some]
  exact ⟨List.mem_eraseDups.mp (List.getElem_mem a),List.mem_eraseDups.mp (List.getElem_mem b),
    fun e => (by decide : (0:Nat)≠1) ((Arms.distinct w).getElem_inj.mp e)⟩

theorem support (w : Word) : members w.eraseDups=members w := by
  funext i
  exact propext List.mem_eraseDups

theorem counter {r : Packet} (g : Valid m n Q P r) :
    Failure r.ids.length m n Q P (members r.ids) (graph r.high) (graph r.low) :=
  ⟨⟨r.ids,Nat.le_refl _,fun _ p => p⟩,r.bound,r.source,r.dest,g.2⟩

#print axioms marks
#print axioms support
#print axioms counter
end HistoryArtifact
end Envelope
