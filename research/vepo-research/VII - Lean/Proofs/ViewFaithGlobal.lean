import ViewFaithAlias
namespace Envelope
namespace HistoryFaithRepair
open HistoryColdRepair Cache.PastView HistoryBranchRepair HistoryBranchBoundary HistoryBranchDiagnosis HistoryBranchCompact HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

open Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence
  Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder
  Cache.Compile Cache.BudgetCompare
variable {E O U : Type} {ts : List (List (Event (Pattern n) E))}

variable {D : List (Pattern n)} {rawOnly : Bool}

variable {mode : Option Bool} {xs : List (Pattern n)}

open Cache.SingletonTrace
variable {K : Type} {label : Label (Pattern n) E O} {key : Pattern n → K}
  {cap : Cap K} {b : Nat} {ys : List (Pattern n)}

variable {us : List (List (Event (Pattern n) E))} {anchor : List (Event (Pattern n) E)}
  {G : Nat → View K E → O}

open Cache.ViewLoop Cache.ViewShared Cache.ViewReset
variable {p : View K E → List K} {schedule : Label (Pattern n) E Nat}

open HistoryViewRepair Cache.Recode
variable {vs : List (List (Event (Pattern n) E))}

def Matches (ts : List (List (Event (Pattern n) E))) (xs : List (Pattern n))
    (key : Pattern n → K) (f : Pattern n → Word → R) (ws : List Word) :=
  ∀ x∈Numbering.hits ts, ∀ y∈entries ts++xs, EqualOn f x y ws ↔ key x=key y

theorem identify (h : Matches ts xs key f ws) (o : LegalList n ws)
    (a : Complete (HistoryBranchAugment.add ts xs) f) :
    SafeOn ts key xs ↔ Global ts f ws := by
  have e : Global ts f ws ↔ Global (HistoryBranchAugment.add ts xs) f ws := by
    simp only [Global,(HistoryBranchAugment.stable ts xs).1]
  rw [e,← a ws o]
  simp only [HistoryBranchCorpus.Fits,NoAlias,(HistoryBranchAugment.stable ts xs).1,
    (HistoryBranchAugment.stable ts xs).2]
  exact ⟨fun r x m y v z => (r x m y v ((h x m y v).mp z)).symm,
    fun r x m y v z => (r x m y v ((h x m y v).mpr z)).symm⟩

theorem globalLaw (a : anchor∈ts) (o : LegalList n ws)
    (m : Matches (ts++us) (solve mode (ts++us) b).2 key f ws)
    (r : ∀ vs : List (List (Event (Pattern n) E)), HistoryBranchDiagnosis.passes mode vs=true →
      Complete vs f) :
    FaithGoal mode ts us key anchor cap b ↔
      Goal mode ts us key anchor cap b ∧ Global (ts++us) f ws := by
  rw [minimum a]
  apply and_congr_right
  intro h
  have z := (HistoryBranchRepair.law _ _ _).mpr ((factor a).mp h).1
  exact identify m o (r _ (HistoryBranchRepair.success z).2.1)

theorem rawLaw (a : anchor∈ts) (o : LegalList n ws) (c : Cap (List Bool)) :
    FaithGoal (some true) ts us (replies rawBit ws) anchor c b ↔
      Goal (some true) ts us (replies rawBit ws) anchor c b ∧
      Global (ts++us) HistoryBranchRaw.raw ws :=
  globalLaw a o (fun _ _ _ _ => rawBitLaw o) (fun _ => (rawTest _).mp)

theorem jointLaw (a : anchor∈ts) (o : LegalList n ws) (c : Cap (List (Bool × Bool))) :
    FaithGoal (some false) ts us (replies bothBits ws) anchor c b ↔
      Goal (some false) ts us (replies bothBits ws) anchor c b ∧ Global (ts++us) answer ws :=
  globalLaw a o (fun _ _ _ _ => bitLaw o) (fun _ => (jointTest _).mp)

open HistoryBranchAdaptive

theorem reducedLaw (a : anchor∈ts) (o : LegalList n ws) (c : Cap (List Bool)) :
    FaithGoal none ts us (profile (ws.map (extract n))) anchor c b ↔
      Goal none ts us (profile (ws.map (extract n))) anchor c b ∧ Global (ts++us) answers ws :=
  globalLaw a o (fun _ _ _ _ => HistoryBranchHierarchy.equal o) (fun _ => (reducedTest _).mp)

#print axioms identify
#print axioms globalLaw
#print axioms rawLaw
#print axioms jointLaw
#print axioms reducedLaw
end HistoryFaithRepair
end Envelope
