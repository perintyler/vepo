import PoolObstruction
namespace Envelope
namespace HistoryBranchSupport
open HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {ts : List (List (Event (Pattern n) E))} {x y : Pattern n}

def Peak (ts : List (List (Event (Pattern n) E))) :=
  ∀ i x, x∈Numbering.hits ts →
    (∀ y∈Numbering.hits ts, Dominates x y i → Dominates y x i) →
    toggled x i∈entries ts

theorem tops (ts : List (List (Event (Pattern n) E))) :
    Supported ts ↔ Peak ts := by
  constructor
  · intro a j z p m
    obtain ⟨v,h,t,d⟩ := a z p j
    have r := m v h d
    have e (l) (g : l≠j) : z l=v l :=
      Bool.eq_iff_iff.mpr ⟨d l g,r l g⟩
    by_cases b : z j=v j
    · have k : z=v := funext fun l => by
        by_cases w : l=j
        · rw [w,b]
        exact e l w
      rw [k]
      exact t
    have k : toggled z j=v := by
      funext l
      by_cases w : l=j
      · subst l
        cases c : z j <;> cases f : v j <;> simp [toggled,c,f] at b ⊢
      simp [toggled,w,e l w]
    rw [k]
    exact Numbering.included h
  intro a z p j
  have trans (v r b : Pattern n) (f : Dominates v r j) (g : Dominates r b j) :
      Dominates v b j := fun l h t => g l h (f l h t)
  obtain ⟨v,h,d,b⟩ := HistoryFrontier.selectMin
    (r':=fun x y => Dominates y x j) (p:=fun x => Dominates z x j)
    (L:=Numbering.hits ts) (fun _ _ _ f g => trans _ _ _ g f)
    ⟨z,p,fun _ _ t => t⟩
  exact ⟨v,h,a j v h (fun y u t => b y u (trans _ _ _ d t) t),d⟩

#print axioms tops
end HistoryBranchSupport
end Envelope
