import BranchCertificate
namespace Envelope
namespace HistoryBranchTest
open HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

def scan (qs : List (Fin n)) (d : Nat) : Word :=
  qs.map (fun i => i.val+2) ++ List.replicate d (n+3)

theorem contains {d : Nat} : x∈scan qs d ↔ (∃ i∈qs, x=i.val+2) ∨ (d≠0 ∧ x=n+3) := by
  simp [scan,List.mem_replicate,eq_comm]

theorem permitted (qs : List (Fin n)) (d : Nat) :
    Over (HistoryBranchClass.allowed n) (scan qs d) := by
  intro x m
  rcases contains.mp m with ⟨i,_,rfl⟩|⟨_,rfl⟩
  · exact .inl (leaf i)
  exact .inr (.inr rfl)

theorem active (p : qs≠[]) {d : Nat} (q : d≠0) : Active n (scan qs d) := by
  refine ⟨contains.mpr (.inr ⟨q,rfl⟩),?_,?_⟩
  · intro h
    rcases contains.mp h with ⟨i,_,v⟩|⟨_,v⟩ <;> omega
  obtain ⟨i,m⟩ := List.exists_mem_of_ne_nil _ p
  exact ⟨i,contains.mpr (.inl ⟨i,m,rfl⟩)⟩

theorem count (s : Pattern n) (qs : List (Fin n)) (d : Nat) :
    losses s (scan qs d)=(qs.filter s).length ∧ (scan qs d).count (n+3)=d := by
  induction qs with
  | nil =>
    induction d with
    | zero => simp [losses,scan]
    | succ d ih =>
      simp only [scan,List.map_nil,List.nil_append,List.replicate_succ,losses,List.map_cons,
        List.sum_cons,List.count_cons_self] at *
      simp [HistoryBranchRaw.penalty]
  | cons i l ih =>
    have a : HistoryBranchRaw.penalty s (i.val+2)=(if s i then 1 else 0) := by
      simp [HistoryBranchRaw.penalty,show i.val≠n by omega,show i.val+2≤n+1 by omega]
    have b : (i.val+2==n+3)=false := by simp;omega
    simp only [scan,List.map_cons,List.cons_append,losses,List.sum_cons,List.count_cons,b,a,
      List.filter_cons] at *
    split <;> simp_all <;> omega

theorem threshold (s : Pattern n) (p : qs≠[]) {d : Nat} (q : d≠0) :
    HistoryBranchRaw.test s (scan qs d) ↔ (qs.filter s).length<d := by
  rw [HistoryBranchRaw.test,and_iff_right (active p q),(count s qs d).1,(count s qs d).2]

#print axioms contains
#print axioms permitted
#print axioms active
#print axioms count
#print axioms threshold
end HistoryBranchTest
end Envelope
