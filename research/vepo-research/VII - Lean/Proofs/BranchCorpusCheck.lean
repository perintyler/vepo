import BranchCorpusBits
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

variable {p : Label (Pattern n) E O} {q : Label (Pattern n) E U}
  [DecidableEq O] [DecidableEq U]

theorem transfer {K : Type} [DecidableEq K] (key : Pattern n → K)
    (c : Complete ts f) (o : LegalList n ws)
    (z : ∀ x y, EqualOn f x y ws ↔ key x=key y) :
    (Recode.Faithful (corpus ts) id (replies f ws) ∧ Preserves (corpus ts) id p q) ↔
      Global ts f ws ∧ compareLabels ts key p q 1 (fun _ => 0) (fun _ => 1)=true := by
  have h (a : Global ts f ws) : Recode.Faithful (corpus ts) id key := by
    refine ⟨fun _ _ _ _ e => congrArg key e,?_⟩
    intro x u y _ e
    exact a x (Numbering.hit.mpr u) y ((z x y).mpr e.symm)
  rw [faithful,c ws o]
  exact ⟨fun ⟨a,b⟩ => ⟨a,(Recode.finite (h a)).mp b⟩,
    fun ⟨a,b⟩ => ⟨a,(Recode.finite (h a)).mpr b⟩⟩

theorem checked (c : JointSupport ts) (o : LegalList n ws) :
    (Recode.Faithful (corpus ts) id (replies answer ws) ∧ Preserves (corpus ts) id p q) ↔
      Global ts answer ws ∧
        compareLabels ts (replies bothBits ws) p q 1 (fun _ => 0) (fun _ => 1)=true :=
  transfer _ (law.mpr c) o fun _ _ => bitLaw o

theorem checkedRaw (c : RawSupport ts) (o : LegalList n ws) :
    (Recode.Faithful (corpus ts) id (replies HistoryBranchRaw.raw ws) ∧
      Preserves (corpus ts) id p q) ↔
      Global ts HistoryBranchRaw.raw ws ∧
        compareLabels ts (replies rawBit ws) p q 1 (fun _ => 0) (fun _ => 1)=true :=
  transfer _ (rawLaw.mpr c) o fun _ _ => rawBitLaw o

#print axioms transfer
#print axioms checked
#print axioms checkedRaw
end HistoryBranchCorpus
end Envelope
