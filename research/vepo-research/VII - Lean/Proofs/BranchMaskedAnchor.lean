import BranchMaskedGate
namespace Envelope
namespace HistoryBranchMask
open HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

theorem total (s : Pattern n) (i j : Fin n) :
    countOn s [i,j]=bit s i+bit s j := by rw [plus,plus];rfl

theorem shared (p : Trapped s t u v) (d : u i≠v i) (a : s j=true) (b : t j=true) :
    Gate s t u v [i,j] := by
  have e := identical p (a.trans b.symm)
  have r := guard (l:=[i,j]) (d:=1) p (by simp) (by decide)
    (by simp [total,bit,a,b]) (by simp [total,bit,a,b])
  have q : u j=true := by
    cases x : u i <;> cases y : v i <;> cases z : v j <;> simp_all [total,bit]
  have h : bit u i≠bit v i := fun e => d (eqBit.mp e)
  have x := bitLe s i
  have y := bitLe t i
  have z := bitLe u i
  have l := bitLe v i
  have m : bit s j=1 := by simp [bit,a]
  have n' : bit t j=1 := by simp [bit,b]
  have k : bit u j=1 := by simp [bit,q]
  have o : bit v j=1 := by simp [bit,← e,q]
  simp only [Gate,total]
  omega

theorem oppositeCount (p : s i≠s j) : countOn s [i,j]=1 := by
  cases a : s i <;> cases b : s j <;> simp_all [total,bit]

theorem balance (p : Trapped s t u v) (d : u i≠v i) (a : s i≠s j) (b : t i≠t j) :
    countOn u [i,j]=1 ∧ countOn v [i,j]=1 := by
  have r := paired p ((oppositeCount a).trans (oppositeCount b).symm)
  have h : bit u i≠bit v i := fun e => d (eqBit.mp e)
  have x := bitLe u i
  have y := bitLe u j
  have z := bitLe v i
  have l := bitLe v j
  simp only [total] at r ⊢
  omega

theorem crossed (p : Trapped s t u v) (d : u i≠v i) (a : s i≠s j) (b : t i≠t j) :
    Gate s t u v [i,i,j] := by
  obtain ⟨q,r⟩ := balance p d a b
  have h : bit u i≠bit v i := fun e => d (eqBit.mp e)
  have x := bitLe s i
  have y := bitLe t i
  have z := bitLe u i
  have l := bitLe v i
  unfold Gate
  rw [plus,plus t,plus u,plus v,oppositeCount a,oppositeCount b,q,r]
  omega

#print axioms total
#print axioms shared
#print axioms oppositeCount
#print axioms balance
#print axioms crossed
end HistoryBranchMask
end Envelope
