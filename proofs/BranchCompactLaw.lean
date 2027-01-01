import BranchCompactReduced
namespace Envelope
namespace HistoryBranchCompact
open HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

def seed (s : Pattern n) :=
  HistoryBranchAugment.add (HistoryBranchSize.sample s) (around s)

theorem seeded (s : Pattern n) : maximal (seed s)=true := by
  rw [reducedTest,seed,HistoryBranchHierarchy.repair]
  exact fun _ h => (HistoryBranchSize.lower (demo s)).mp h

theorem more (s : Pattern n) (b : Bool) :
    check b (seed s)=true ↔ opposites s=[] := by
  have q : check b (seed s)=true ↔ missing b (HistoryBranchSize.sample s) ⊆ around s := by
    cases b
    · rw [jointTest,seed]
      exact (HistoryBranchAugment.law _ _).2
    rw [rawTest,seed]
    exact (HistoryBranchAugment.law _ _).1
  rw [q,List.eq_nil_iff_forall_not_mem]
  constructor
  · intro m t p
    have v := m ((HistoryBranchSize.upper (demo s)).mpr (List.mem_append.mpr (.inr p)))
    exact HistoryBranchSize.disjoint v ((opp _ _).mp p)
  intro a t p
  exact (List.mem_append.mp ((HistoryBranchSize.upper (demo s)).mp p)).resolve_right (a t)

theorem ready (s : Pattern n) :
    run (seed s)=[true,true,true] ↔ ∀ i j, s i=s j := by
  simp only [run,seeded,more,List.cons.injEq,true_and,and_true,and_self,
    List.eq_nil_iff_forall_not_mem,opp,Swap]
  constructor
  · intro h i j
    cases e : s i <;> cases f : s j
    · rfl
    · exact False.elim (h (fun k => !(s k)) ⟨⟨j,f,by simp [f]⟩,i,e,by simp [e]⟩)
    · exact False.elim (h (fun k => !(s k)) ⟨⟨i,e,by simp [e]⟩,j,f,by simp [f]⟩)
    rfl
  rintro a _ ⟨⟨i,e,_⟩,j,f,_⟩
  have m := a i j
  simp [e,f] at m

#print axioms seeded
#print axioms more
#print axioms ready
end HistoryBranchCompact
end Envelope
