import BranchCorpusJoint
namespace Envelope
namespace HistoryBranchCorpus
open HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

open Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence
  Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder
  Cache.Compile Cache.BudgetCompare
variable {E O U : Type} {ts : List (List (Event (Pattern n) E))}

def rawBit (s : Pattern n) (w : Word) :=
  w.contains (n+3) && !(w.contains 1) &&
    (List.finRange n).any (fun i => w.contains (i.val+2)) &&
    decide (losses s w < w.count (n+3))

def bothBits (s : Pattern n) (w : Word) := (rawBit s w,clean s (extract n w))

theorem compute (s : Pattern n) (w : Word) :
    rawBit s w=true ↔ HistoryBranchRaw.test s w := by
  simp [rawBit,HistoryBranchRaw.test,Active,and_assoc]

theorem rawSame (o : Over (HistoryBranchClass.allowed n) w) :
    HistoryBranchRaw.raw s w=HistoryBranchRaw.raw t w ↔ rawBit s w=rawBit t w := by
  rw [HistoryBranchRaw.law _ _ o,Bool.eq_iff_iff,compute,compute]

theorem jointSame (o : Over (HistoryBranchClass.allowed n) w) :
    answer s w=answer t w ↔ bothBits s w=bothBits t w := by
  rw [HistoryBranchJoint.pair _ _ o,bothBits,bothBits,Prod.mk.injEq,← rawSame o,
    HistoryBranchRaw.law _ _ o]

theorem bitLaw (o : LegalList n ws) :
    EqualOn answer s t ws ↔ replies bothBits ws s=replies bothBits ws t := by
  rw [replies,replies,List.map_inj_left]
  exact ⟨fun h w m => (jointSame (o w m)).mp (h _ m),
    fun h w m => (jointSame (o w m)).mpr (h _ m)⟩

theorem rawBitLaw (o : LegalList n ws) :
    EqualOn HistoryBranchRaw.raw s t ws ↔ replies rawBit ws s=replies rawBit ws t := by
  rw [replies,replies,List.map_inj_left]
  exact ⟨fun h w m => (rawSame (o w m)).mp (h _ m),
    fun h w m => (rawSame (o w m)).mpr (h _ m)⟩

#print axioms compute
#print axioms rawSame
#print axioms jointSame
#print axioms bitLaw
#print axioms rawBitLaw
end HistoryBranchCorpus
end Envelope
