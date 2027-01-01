import RangeWave
namespace Envelope
namespace Interval
open AuditWalk
variable {lo mid hi : Edges} {D : Labels} {x y z a b c n m k : Nat} {ids w : Word}

variable {f g : Book}

def allCells (lo : Edges) (ids : Word) (f : Book) :=
  ids.all fun x => (targets ids f).all (testCell lo ids f x)

def included (lo hi : Edges) := lo.all fun e => decide (e∈hi)

def oneBook (lo hi : Edges) (ids : Word) (f : Book) : Option Bool :=
  if included lo hi && audit hi ids f then some (allCells lo ids f) else none

theorem inclusion : included lo hi=true ↔ lo ⊆ hi := by
  simp [included,List.all_eq_true,List.subset_def]

theorem allLaw (a : lo ⊆ hi) (h : Checked hi ids f) :
    allCells lo ids f=true ↔ Uniform ids (Between lo hi) := by
  rw [cellInterval a]
  simp only [allCells,List.all_eq_true]
  constructor
  · intro p x i c v
    exact (testLaw h i).mp (p x i c (used h i v).1) v
  exact fun p x i c _ => (testLaw h i).mpr (p x i c)

theorem oneLaw :
    oneBook lo hi ids f=some true ↔
      lo ⊆ hi ∧ Checked hi ids f ∧ Uniform ids (Between lo hi) := by
  by_cases x : lo ⊆ hi ∧ Checked hi ids f
  · simp [oneBook,inclusion,auditLaw,x.1,x.2,allLaw x.1 x.2]
  simp [oneBook,inclusion,auditLaw,x,←and_assoc]

theorem ambiguous :
    oneBook lo hi ids f=some false ↔
      lo ⊆ hi ∧ Checked hi ids f ∧ ¬Equivalent ids lo hi := by
  by_cases x : lo ⊆ hi ∧ Checked hi ids f
  · simp [oneBook,inclusion,auditLaw,x.1,x.2,←Bool.not_eq_true,
      allLaw x.1 x.2,interval x.1]
  simp [oneBook,inclusion,auditLaw,x,←and_assoc]

theorem reject :
    oneBook lo hi ids f=none ↔ ¬ (lo ⊆ hi ∧ Checked hi ids f) := by
  simp [oneBook,inclusion,auditLaw]

#print axioms oneLaw
#print axioms ambiguous
#print axioms reject
end Interval
end Envelope
