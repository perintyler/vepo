import ForkTree
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

def labels (n : Nat) := 0::List.range' 2 n
def ports : Word := [0,1]
abbrev Stable (B : Nat) := Ballot.Stable (visible ports) B

theorem distinct : (labels n).Nodup := by
  rw [labels,List.nodup_cons]
  exact ⟨by simp [List.mem_range'_1],List.nodup_range' 1⟩

theorem present : i∈labels n ↔ Valid (n+2) i := by
  simp [labels,List.mem_range'_1,Valid]
  omega

open Classical in
noncomputable def reply (i : Nat) (q : Query B) := decide (observed q i)

def pack (q : Stable B) : Query B :=
  ⟨q.val.val.extension,q.val.val.good.late,q.val.val.word,q.val.val.target,q.val.val.small⟩

variable {Q : Type} {f : Nat → Q → Bool}

theorem many (q : Q → Query (n+2)) (a : ∀ i∈labels n, ∀ u, f i u=reply i (q u)) :
    Sparse (labels n) f := by
  intro u
  refine ⟨exception (q u),?_⟩
  intro i m v j t w
  rw [a _ m,a _ t,Bool.eq_iff_iff]
  simp only [reply,decide_eq_true_eq,singleton (q u) (present.mp m) (present.mp t) v w]

theorem price (h : 0<n) (q : Q → Query (n+2))
    (a : ∀ i∈labels n, ∀ u, f i u=reply i (q u))
    (p : Possible (labels n) f e k) : n+e≤k := by
  have l : (labels n).length=n+1 := by simp [labels]
  have := erased distinct (many q a) (by omega) p
  omega

abbrev Policies (B : Nat) := Nat → Ballot.Policy (visible ports) B

open Classical in
noncomputable def response (p : Policies B) (i : Nat) (q : Stable B) :=
  decide (Ballot.sees (p i) (row i) q.val)

theorem stableBit (p : Policies (n+2)) (m : i∈labels n) (q : Stable (n+2)) :
    response p i q=reply i (pack q) := by
  rw [Bool.eq_iff_iff]
  simp only [response,reply,decide_eq_true_eq]
  have u := q.property (row i) (small (present.mp m) (by omega)) (p i) (Ballot.lead _ _)
  exact u.trans (and_iff_right q.val.val.good.many).symm

#print axioms price
#print axioms stableBit
end ForkTests
end Envelope
