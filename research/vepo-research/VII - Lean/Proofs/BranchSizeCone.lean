import BranchHierarchyLaw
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

theorem mapOnce {α β : Type} {l : List α} (f : α → β)
    (inj : ∀ x y, f x=f y → x=y) (a : l.Nodup) : (l.map f).Nodup := by
  induction l with
  | nil => exact .nil
  | cons x l ih =>
    obtain ⟨p,q⟩ := List.nodup_cons.mp a
    refine List.nodup_cons.mpr ⟨?_,ih q⟩
    intro h
    obtain ⟨y,m,e⟩ := List.mem_map.mp h
    exact p (inj _ _ e ▸ m)

def front (b : Bool) (s : Pattern n) : Pattern (n+1) := Fin.cases b s

theorem frontInj (b : Bool) (s t : Pattern n) (e : front b s=front b t) : s=t :=
  funext fun i => congrFun e i.succ

theorem frontMem (b : Bool) (D : List (Pattern n)) (x : Pattern (n+1)) :
    x∈D.map (front b) ↔ x 0=b ∧ (fun i : Fin n => x i.succ)∈D := by
  constructor
  · intro h
    obtain ⟨u,p,rfl⟩ := List.mem_map.mp h
    exact ⟨rfl,p⟩
  rintro ⟨h,p⟩
  refine List.mem_map.mpr ⟨_,p,?_⟩
  funext j
  cases j using Fin.cases
  · exact h.symm
  · rfl

def Fixed (g s t : Pattern n) := ∀ i, g i=false → t i=s i

theorem box (g s : Pattern n) :
    ∃ l : List (Pattern n), l.Nodup ∧ l.length=2^(positive g).length ∧
      ∀ t, t∈l ↔ Fixed g s t := by
  induction n with
  | zero =>
    refine ⟨[s],by simp,by simp [positive],?_⟩
    exact fun t => ⟨fun _ i => Fin.elim0 i,fun _ => List.mem_singleton.mpr (funext fun i => Fin.elim0 i)⟩
  | succ n ih =>
    let a : Pattern n := fun i => g i.succ
    let c : Pattern n := fun i => s i.succ
    obtain ⟨l,u,h,m⟩ := ih a c
    have step (t : Pattern (n+1)) : Fixed g s t ↔
        (g 0=false → t 0=s 0) ∧ Fixed a c (fun i => t i.succ) := by
      refine ⟨fun z => ⟨z 0,fun i => z i.succ⟩,?_⟩
      rintro ⟨z,p⟩ i
      cases i using Fin.cases
      · exact z
      exact p _
    have num : (positive g).length=(positive a).length+(g 0).toNat := by
      cases p : g 0 <;> simp [positive,List.finRange_succ,p,List.filter_map,Function.comp_def,a]
    cases p : g 0 with
    | false =>
      refine ⟨l.map (front (s 0)),mapOnce _ (frontInj _) u,by simp [h,num,p],?_⟩
      intro t
      simp [step,p,frontMem,m]
    | true =>
      refine ⟨l.map (front false) ++ l.map (front true),?_,?_,?_⟩
      · refine List.nodup_append.mpr ⟨mapOnce _ (frontInj _) u,mapOnce _ (frontInj _) u,?_⟩
        rintro t f _ e rfl
        have y := (frontMem _ _ _).mp f
        have z := (frontMem _ _ _).mp e
        simp [y.1] at z
      · simp [num,h,p,Nat.pow_succ,Nat.mul_two]
      intro t
      cases e : t 0 <;> simp [step,p,frontMem,m,e]

#print axioms mapOnce
#print axioms frontInj
#print axioms frontMem
#print axioms box
end HistoryBranchSize
end Envelope
