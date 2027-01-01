import BranchFilter
namespace Envelope
namespace HistoryBranchHidden
open HistoryBranchBias HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

theorem neighbors (u : Solo n U) (a : Advantage n U x) (s : Fin n → Bool)
    (q : Fin n) (e : q.val+2∉U.parents x) :
    ¬Reach (via U s) x (q.val+2) ∧ ¬Reach (via U s) (q.val+2) x := by
  constructor
  · rintro ⟨_,r⟩
    obtain ⟨y,_,p,v,_⟩ := starts u a.1 (u.2.1 _ (leaf q)) r
    rcases paths v.2 with b|⟨b,_⟩|b
    · exact e (b.1 ▸ p)
    · have := HistoryBranches.two b;omega
    omega
  rintro ⟨_,h⟩
  exact ((sep u s).2 _ _ _ (oldPath u (leaf q) h)).2 a.1

theorem reduce (u : Solo n U) (a : Advantage n U x) (s : Fin n → Bool)
    (q : Fin n) (e : q.val+2∉U.parents x) :
    maxima (via U s) [q.val+2,x]=[q.val+2,x] := by
  obtain ⟨p,r⟩ := neighbors u a s q e
  have y : x≠q.val+2 := fun h => u.2.1 _ (leaf q) (h ▸ a.1)
  have l : [q.val+2,x].eraseDups=[q.val+2,x] := by
    simp [List.eraseDups,List.eraseDupsBy,List.eraseDupsBy.loop,show (x==q.val+2)=false by simpa]
  unfold maxima
  rw [l]
  simp [p,r,y]

theorem common (u : Solo n U) (a : Advantage n U x) (q : Fin n)
    (e : q.val+2∉U.parents x) (z : Envelope.Sum (via U s) [q.val+2,x] c k) :
    (c=0 ∧ 3≤k) ∨ (c=1 ∧ price s q+1≤k) := by
  obtain ⟨i,j,p,r,rfl⟩ := HistoryPairCost.split z
  have b := oldPath u (leaf q) p
  have d : c≤1 := by
    rcases paths b.2 with ⟨h,_⟩|⟨w,_⟩|w
    · subst c; exact False.elim ((neighbors u a s q e).1 ⟨j,r⟩)
    · have := HistoryBranches.two w;omega
    omega
  have l := (costs u a s).2.2 _ _ d r
  rcases (show c=0 ∨ c=1 by omega) with rfl|rfl
  · have b' : i≠0 := fun h => Nat.succ_ne_zero _ ((graph s).diagonal.zero _ _ (h ▸ b))
    omega
  have t := (score s q).2 _ _ (pairSum (j:=0) b ⟨by unfold visible;omega,.self _⟩)
  unfold Before at t
  omega

#print axioms neighbors
#print axioms reduce
#print axioms common
end HistoryBranchHidden
end Envelope
