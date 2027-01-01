import BranchProjectionLaw
namespace Envelope
namespace HistoryBranchHierarchy
open HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

open HistoryBranchAdaptive HistoryBranchSupport
variable {gs : List (Pattern n)}

def includesAt (s t : Pattern n) (i : Fin n) :=
  (List.finRange n).all fun j => j == i || !(s j) || t j

def high (D : List (Pattern n)) (s : Pattern n) (i : Fin n) :=
  D.all fun t => !(includesAt s t i) || includesAt t s i

def ask (D : List (Pattern n)) (t : Pattern n) :=
  D.any fun s => (List.finRange n).any fun i => high D s i && change s t i

def reduced (ts : List (List (Event (Pattern n) E))) :=
  (cube n).filter fun t => ask (Numbering.hits ts) t && !(present (entries ts) t)

theorem includesLaw : includesAt s t i=true ↔ Dominates s t i := by
  simp [includesAt,Dominates]
  grind

theorem highLaw : high D s i=true ↔ topAt D s i := by
  simp only [high,List.all_eq_true,Bool.or_eq_true,Bool.not_eq_true',Bool.eq_false_iff,
    Ne,includesLaw,topAt]
  grind

theorem askLaw : ask D t=true ↔ demand D t := by
  simp only [ask,List.any_eq_true,List.mem_finRange,true_and,Bool.and_eq_true,
    highLaw,changeLaw,demand]

theorem member : t∈reduced ts ↔ demand (Numbering.hits ts) t ∧ t∉entries ts := by
  simp only [reduced,List.mem_filter,listed,true_and,Bool.and_eq_true,Bool.not_eq_true',
    Bool.eq_false_iff,Ne,presentLaw,askLaw]

theorem unique (ts : List (List (Event (Pattern n) E))) : (reduced ts).Nodup :=
  (once n).filter _

theorem repair (l : List (Pattern n)) :
    Complete (add ts l) answers ↔ reduced ts ⊆ l := by
  rw [demandLaw,(stable ts l).1,(stable ts l).2]
  constructor
  · intro h x m
    obtain ⟨p,q⟩ := member.mp m
    exact (List.mem_append.mp (h x p)).resolve_left q
  intro p x r
  by_cases a : x∈entries ts
  · exact List.mem_append.mpr (.inl a)
  exact List.mem_append.mpr (.inr (p (member.mpr ⟨r,a⟩)))

#print axioms includesLaw
#print axioms highLaw
#print axioms askLaw
#print axioms member
#print axioms unique
#print axioms repair
end HistoryBranchHierarchy
end Envelope
