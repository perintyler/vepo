import BranchAdaptiveLaw
namespace Envelope
namespace HistoryBranchRaw
open HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

def hub (n x : Nat) := if x=0 then 0 else if x=n+3 then 2 else 1

def charge (s : Pattern n) (x : Nat) :=
  if x=1 then 0 else if x=n+2 then 2 else
    if h : 2≤x ∧ x≤n+1 then price (complement s) ⟨x-2,by omega⟩ else 1

abbrev graphOf (s : Pattern n) := row2 (complement s)

def Least (s : Pattern n) (x c k : Nat) :=
  graphOf s x c k ∧ ∀ j, graphOf s x c j → k≤j

theorem stem (s : Pattern n) :
    Least s (n+2) 0 1 ∧ Least s (n+2) 1 2 := by
  have a : ∀ c j, graphOf s (n+2) c j → c≤1 → 1+c≤j := by
    intro c j p b
    cases p with
    | old e => have := e.1;unfold visible at this;omega
    | self => omega
    | @step _ y _ _ _ e r =>
      simp [attach] at e
      subst y
      rcases paths (HistoryBranchPair.fromOld (Nat.zero_le _) r).2 with l|⟨_,_⟩|l <;> omega
  exact ⟨⟨.step (.inl rfl) (by simp [attach] : 0∈(attach n).parents (n+2))
    (.old ⟨Nat.zero_le _,.self _⟩),fun j p => a 0 j p (by decide)⟩,
    ⟨.step (.inl rfl) (by simp [attach] : 0∈(attach n).parents (n+2))
    (.old ⟨Nat.zero_le _,.step ⟨Nat.zero_le _,.inl ⟨rfl,rfl⟩⟩ (.self _)⟩),
    fun j p => a 1 j p (by decide)⟩⟩

theorem site (s : Pattern n) (o : HistoryBranchClass.allowed n x) :
    Least s x 1 (charge s x) ∧ (x≠1 → Least s x 0 (hub n x)) := by
  rcases o with a|rfl|rfl
  · by_cases b : x=0
    · subst x
      simp [charge,hub]
      exact ⟨⟨.old ⟨a,.step ⟨a,.inl ⟨rfl,rfl⟩⟩ (.self _)⟩,fun j r => by
        rcases paths (HistoryBranchPair.fromOld a r).2 with l|⟨_,_⟩|l <;> omega⟩,
        ⟨.old ⟨a,.self _⟩,fun _ _ => Nat.zero_le _⟩⟩
    by_cases d : x=1
    · subst x
      simp [charge]
      exact ⟨.old ⟨a,.self _⟩,fun _ _ => Nat.zero_le _⟩
    unfold visible at a
    let q : Fin n := ⟨x-2,by omega⟩
    have e : x=q.val+2 := by simp [q]; omega
    simp [charge,hub,b,d,show x≠n+2 by omega,show x≠n+3 by omega,show 2≤x by omega,a]
    change Least s x 1 (price (complement s) q) ∧ Least s x 0 1
    rw [e]
    obtain ⟨u,j,p,r,v⟩ := HistoryPairCost.split (score (complement s) q).1
    have := dag r.2
    refine ⟨⟨.old (by rw [show price (complement s) q=u by omega];exact p),?_⟩,
      ⟨.old ⟨leaf q,.step ⟨leaf q,.inr ⟨by omega,.inl rfl⟩⟩ (.self _)⟩,?_⟩⟩
    · intro m t
      have z := (score (complement s) q).2 _ _ (pairSum (j:=0)
        (HistoryBranchPair.fromOld (leaf q) t) ⟨by unfold visible;omega,.self _⟩)
      unfold Before at z
      omega
    intro m t
    rcases paths (HistoryBranchPair.fromOld (leaf q) t).2 with l|⟨_,_⟩|l <;> omega
  · simp [charge,hub]
    exact ⟨(stem s).2,(stem s).1⟩
  simp [charge,hub]
  exact ⟨⟨toRoot _,fun j p => by have := ends p (by unfold visible;omega);omega⟩,
    ⟨toHub _,fun j p => by have := ends p (by unfold visible;omega);omega⟩⟩

#print axioms stem
#print axioms site
end HistoryBranchRaw
end Envelope
