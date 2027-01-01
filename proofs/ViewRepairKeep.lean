import ViewHitCases
namespace Envelope
namespace HistoryViewRepair
open HistoryColdRepair Cache.PastView HistoryBranchRepair HistoryBranchBoundary HistoryBranchDiagnosis HistoryBranchCompact HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

variable {mode : Option Bool} {xs : List (Pattern n)}

open Cache.SingletonTrace
variable {K : Type} {label : Label (Pattern n) E O} {key : Pattern n → K}
  {cap : Cap K} {b : Nat} {ys : List (Pattern n)}

variable {us : List (List (Event (Pattern n) E))} {anchor : List (Event (Pattern n) E)}
  {G : Nat → View K E → O}

open Cache.ViewLoop Cache.ViewShared Cache.ViewReset
variable {p : View K E → List K} {schedule : Label (Pattern n) E Nat}

theorem unchanged (a : anchor∈ts) :
    Follows (corpus (HistoryBranchAugment.add (ts++us) xs))
      (labelAt (corpus ts) key anchor d) key cap p ↔
    Follows (union (corpus ts) (corpus us)) (labelAt (corpus ts) key anchor d) key cap p := by
  have z : Init (corpus ts) (old key d id) (observe key d [] anchor) :=
    ⟨anchor,a,rfl⟩
  rw [show HistoryBranchAugment.add (ts++us) xs =
    ts++HistoryBranchAugment.add us xs by simp [HistoryBranchAugment.add],unite]
  unfold labelAt
  rw [ViewLoop.rule z,ViewLoop.rule z]
  apply and_congr_right
  intro _
  constructor
  · rintro h s e t ⟨q,x,y,m,rfl,rfl,rfl⟩
    exact h _ _ _ ⟨q,x,y,List.mem_append.mpr (.inl m),rfl,rfl,rfl⟩
  rintro h s e t ⟨q,x,y,m,rfl,rfl,rfl⟩
  rcases List.mem_append.mp m with v|v
  · exact h _ _ _ ⟨q,x,y,v,rfl,rfl,rfl⟩
  obtain ⟨i,_,u⟩ := List.mem_map.mp v
  have r : x∈[((Except.ok i : Except E (Pattern n)),false)] := by rw [u];simp
  obtain rfl := List.mem_singleton.mp r
  trivial

theorem canAfter (a : anchor∈ts) :
    ViewInterval.Can (corpus ts) (corpus (HistoryBranchAugment.add us xs)) key
      (fun _ => id) anchor cap d ↔
    ViewInterval.Can (corpus ts) (corpus us) key (fun _ => id) anchor cap d := by
  apply exists_congr
  intro v
  have h := unchanged (us:=us) (xs:=xs) (key:=key) (cap:=cap) (p:=v) (d:=d) a
  rw [show HistoryBranchAugment.add (ts++us) xs =
    ts++HistoryBranchAugment.add us xs by simp [HistoryBranchAugment.add],unite] at h
  exact h

#print axioms unchanged
#print axioms canAfter
end HistoryViewRepair
end Envelope
