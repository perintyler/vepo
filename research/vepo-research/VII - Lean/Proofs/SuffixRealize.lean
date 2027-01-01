import SuffixCapacity
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

variable {c : Letter} {vs : List Nat} {n : Nat}

theorem swapScore (w t : Word) : score w t=score t w := by
  apply Nat.le_antisymm
  · obtain ⟨z,⟨a,b⟩,e⟩ := achieve w t
    rw [← e]; exact bound _ _ _ ⟨b,a⟩
  obtain ⟨z,⟨a,b⟩,e⟩ := achieve t w
  rw [← e]; exact bound _ _ _ ⟨b,a⟩

theorem ignoreHead (h : c∉t) : table t (c::w)=table t w := by
  apply sameRows
  rintro p r rfl
  rw [swapScore,swapScore w,noLetter (by simp_all)]

theorem realize (h : t.Nodup) (r : vs∈profiles t.length) :
    ∃ w, List.Sublist w t ∧ table t w=vs := by
  induction t generalizing vs with
  | nil =>
    have : vs=[0] := by simpa [profiles] using r
    subst vs
    exact ⟨[],List.Sublist.refl _,rfl⟩
  | cons c t ih =>
    obtain ⟨a,b⟩ := List.nodup_cons.mp h
    rw [List.length_cons,profiles,List.mem_flatMap] at r
    obtain ⟨l,q,p⟩ := r
    obtain ⟨w,m,rfl⟩ := ih b q
    simp only [choices,List.mem_cons,List.not_mem_nil,or_false] at p
    rcases p with rfl|rfl
    · have n : c∉w := fun z => a (m.subset z)
      exact ⟨w,m.cons c,by rw [runTable,runTable,cells,noLetter n,front]⟩
    have k : score (c::w) (c::t)=score w t+1 := by
      simpa [Nat.add_comm] using expose [c] w t
    have g := ignoreHead (w:=w) a
    rw [runTable,runTable] at g
    exact ⟨c::w,m.cons_cons _,by rw [runTable,runTable,cells,k,front,g]⟩

theorem tails {r : Nat} (h : table (c::t) w=r::vs) : table t w=vs := by
  rw [runTable,cells] at h
  exact (runTable ..).trans (List.cons.inj h).2

#print axioms realize
end Residual
end Alignment
end CutModel
