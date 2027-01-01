import BranchCorpusKeys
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

theorem flipNe (s : Pattern n) (i : Fin n) : toggled s i≠s :=
  HistoryBranchLocal.ne (.inl ⟨i,rfl⟩)

theorem anyFlip (h : Complete ts answer) (p : s∈Numbering.hits ts) (i : Fin n) :
    ∃ x∈Numbering.hits ts, toggled x i∈entries ts := by
  apply Classical.byContradiction
  intro a
  have l : Fits ts answer (skipBit i) := by
    intro x d y q e
    by_cases b : x=y
    · exact b.symm
    have z := flipOnly ((omitLaw (jointChannel n)).mp e) b
    exact False.elim (a ⟨x,d,z ▸ q⟩)
  have k := (h _ (omitSafe i)).mp l
  exact flipNe s i (k s p _ ((omitLaw (jointChannel n)).mpr
    (fun j m => by simp [toggled,m])))

theorem enough (a : JointSupport ts) (o : LegalList n ws) (m : Fits ts answer ws) :
    Global ts answer ws := by
  intro x p
  apply sufficient (jointChannel n).chain (A:=Required x) (fun _ => id) ws o
  intro y r e
  by_cases b : Above x y
  · exact m _ p y (a.1 x p y r b) e
  obtain ⟨i,h⟩ := bottom r b
  obtain ⟨z,q,u⟩ := a.2 x p i
  have v : EqualOn answer (zero n) (point i) ws := by
    rcases h with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
    · exact e
    exact fun w j => (e w j).symm
  exact False.elim (flipNe z i (m z q _ u (fun w j => parallel (o w j) (v w j) z)))

theorem law : Complete ts answer ↔ JointSupport ts := by
  constructor
  · intro h
    exact ⟨fun _ p _ r b => acquire h p (above (jointChannel n) r b) (HistoryBranchLocal.ne r),
      fun _ p => anyFlip h p⟩
  intro a l o
  exact ⟨enough a o,back⟩

theorem weaker (h : RawSupport ts) : JointSupport ts :=
  ⟨fun s p t z _ => h s p t z,fun s p i => ⟨s,p,h s p _ (.inl ⟨i,rfl⟩)⟩⟩

#print axioms flipNe
#print axioms anyFlip
#print axioms enough
#print axioms law
#print axioms weaker
end HistoryBranchCorpus
end Envelope
