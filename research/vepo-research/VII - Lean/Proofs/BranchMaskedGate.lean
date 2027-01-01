import BranchMasked
namespace Envelope
namespace HistoryBranchMask
open HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

def bit (s : Pattern n) (i : Fin n) := if s i then 1 else 0

theorem bitLe (s : Pattern n) (i : Fin n) : bit s i≤1 := by
  unfold bit;split <;> decide

theorem eqBit : bit s i=bit t j ↔ s i=t j := by
  cases a : s i <;> cases b : t j <;> simp [bit,a,b]

theorem plus (s : Pattern n) (i : Fin n) (l : List (Fin n)) :
    countOn s (i::l)=bit s i+countOn s l := by
  cases a : s i <;> simp [bit,countOn,a,Nat.add_comm]

def Gate (s t u v : Pattern n) (l : List (Fin n)) :=
  1≤countOn s l ∧ countOn s l≤2 ∧ 1≤countOn t l ∧ countOn t l≤2 ∧
  1≤countOn u l ∧ countOn u l≤2 ∧ 1≤countOn v l ∧ countOn v l≤2 ∧
  countOn u l≠countOn v l

theorem context (p : Trapped s t u v) (g : Gate s t u v l) (a : s j=t j) :
    s j=u j := by
  have h := identical p a
  have z (x : Pattern n) : countOn x (j::j::l)=bit x j+bit x j+countOn x l := by
    rw [plus,plus,Nat.add_assoc]
  unfold Gate at g
  by_cases b : s j=u j
  · exact b
  let d := if s j then 2 else 4
  have e := guard (l:=j::j::l) (d:=d) p (by simp) (by unfold d;split <;> decide)
  simp only [z,bit,← a,← h,d] at e
  cases r : s j <;> cases q : u j <;> simp [r,q] at e b <;> omega

#print axioms bitLe
#print axioms eqBit
#print axioms plus
#print axioms context
end HistoryBranchMask
end Envelope
