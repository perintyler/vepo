import BranchRawRace
namespace Envelope
namespace HistoryBranchRaw
open HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

theorem shift (o : Over (HistoryBranchClass.allowed n) w)
    (e : cost s w=cost t w) (p : Envelope.Sum (graphOf s) w c k) :
    ∃ j, Envelope.Sum (graphOf t) w c j ∧ j≤k := by
  by_cases d : c=1
  · subst c
    exact ⟨_,(rootCost t o).1,e ▸ (rootCost s o).2 k p⟩
  exact ⟨_,HistoryBranchBias.keeps (complement t) d p,Nat.le_refl _⟩

theorem forward (o : Over (HistoryBranchClass.allowed n) w)
    (e : cost s w=cost t w) (p : raw s w c) : raw t w c := by
  obtain ⟨a,k,b,h⟩ := p
  obtain ⟨j,v,z⟩ := shift o e b
  refine ⟨a,j,v,?_⟩
  intro x i u
  obtain ⟨l,y,q⟩ := shift o e.symm u
  have := h _ _ y
  unfold Before at *
  omega

theorem localCost (a : ∀ i : Fin n, i.val+2∈w → s i=t i) : cost s w=cost t w := by
  unfold cost
  congr 1
  apply List.map_congr_left
  intro x p
  unfold charge
  split
  · rfl
  split
  · rfl
  split
  · next h =>
    let i : Fin n := ⟨x-2,by omega⟩
    have m : i.val+2∈w := by rw [show i.val+2=x by simp [i];omega];exact p
    change price (complement s) i=price (complement t) i
    simp [price,complement,a i m]
  rfl

theorem force (s : Pattern n) (o : Over (HistoryBranchClass.allowed n) w) (r : 1∈w) :
    raw s w c ↔ 2≤w.length ∧ c=1 := by
  have z (d j : Nat) (u : Envelope.Sum (graphOf s) w d j) : d=1 := by
    obtain ⟨_,p⟩ := Arms.reachable u r
    exact Classical.byContradiction fun a => HistoryBranchBias.notRoot
      (HistoryBranchPair.fromOld (by unfold visible;omega) p) a rfl
  constructor
  · rintro ⟨a,k,h,_⟩
    exact ⟨a,z _ _ h⟩
  rintro ⟨a,rfl⟩
  have h := rootCost s o
  refine ⟨a,_,h.1,fun d j p => ?_⟩
  obtain rfl := z _ _ p
  have := h.2 _ p
  unfold Before
  omega

theorem flat (s t : Pattern n) (o : Over (HistoryBranchClass.allowed n) w)
    (b : ¬Active n w) : raw s w=raw t w := by
  funext c
  apply propext
  by_cases r : 1∈w
  · rw [force s o r,force t o r]
  by_cases a : n+3∈w
  · have e : cost s w=cost t w :=
      localCost fun i m => False.elim (b ⟨a,r,i,m⟩)
    exact ⟨forward o e,forward o e.symm⟩
  have u : Over (fun x => visible n x ∨ (short n).fresh x) w := by
    intro x p
    rcases o x p with d|d
    · exact .inl d
    exact .inr (d.resolve_right fun h => a (h ▸ p))
  unfold raw graphOf
  rw [restricted _ a,restricted _ a]
  exact (HistoryBranchLimit.family (HistoryBranchClass.apart (complement s))
    (HistoryBranchClass.apart (complement t)) (fun _ _ => Nat.le_refl _) u).2.1 c

#print axioms shift
#print axioms forward
#print axioms localCost
#print axioms force
#print axioms flat
end HistoryBranchRaw
end Envelope
