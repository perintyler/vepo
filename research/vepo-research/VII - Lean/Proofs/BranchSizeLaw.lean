import BranchSizeFlip
namespace Envelope
namespace HistoryBranchSize
open HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

def cost (n k : Nat) := n+2^n+1-2^k-2^(n-k)

theorem law (p : Single ts s) :
    (reduced ts).length=n ∧ ∀ b, (missing b ts).length=cost n (positive s).length := by
  have v : (around s).length=n := by simp [around]
  refine ⟨(sameSize (HistoryBranchHierarchy.unique ts) (aroundOnce s) (fun _ => lower p)).trans v,?_⟩
  intro b
  have u : (around s ++ opposites s).Nodup := by
    refine List.nodup_append.mpr ⟨aroundOnce s,(once n).filter _,?_⟩
    rintro x m _ h rfl
    exact disjoint m ((opp _ _).mp h)
  rw [sameSize (HistoryBranchAugment.unique b ts) u (fun _ => upper p),List.length_append,v]
  have h := count s
  unfold cost
  omega

theorem gap (p : Single ts s) (a : (positive s).length=1) (b : Bool) :
    (missing b ts).length+1=(reduced ts).length+2^(n-1) := by
  have z : 1≤n := by
    have h := splitCount s (List.finRange n)
    rw [List.length_finRange] at h
    unfold positive at a
    omega
  rw [(law p).1,(law p).2,a,cost]
  have e : 2^n=2^(n-1)*2 := by
    rw [← Nat.pow_succ,Nat.succ_eq_add_one,Nat.sub_add_cancel z]
  omega

def sample (s : Pattern n) : List (List (Event (Pattern n) Unit)) :=
  [[(.ok s,false),(.ok s,true)]]

theorem demo (s : Pattern n) : Single (sample s) s := by
  simp [Single,sample,Numbering.hits,entries,Except.toOption]

def totals (s : Pattern n) :=
  [(reduced (sample s)).length,(missing false (sample s)).length,(missing true (sample s)).length]

#print axioms law
#print axioms gap
#print axioms demo
end HistoryBranchSize
end Envelope
