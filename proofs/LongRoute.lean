import ShallowBlind
namespace Envelope
namespace Arms

def ramp (B r : Nat) : Extension where
  fresh x := B ≤ x ∧ x ≤ B+r
  parents x := if x=B then [0] else if x=B+r then [x-1,1] else [x-1]

variable {B r d i c n : Nat}

theorem size (B r : Nat) : Size (ramp B r) (r+1) := by
  refine ⟨(List.range (r+1)).map (B+·),by simp,?_⟩
  intro x h
  change B ≤ x ∧ x ≤ B+r at h
  exact List.mem_map.mpr ⟨x-B,List.mem_range.mpr (by omega),by omega⟩

theorem legal (B r : Nat) : Legal tips (ramp B r) := by
  refine ⟨⟨B+r+1,fun _ h => Nat.lt_succ_of_le h.2⟩,id,?_⟩
  rintro x ⟨l,g⟩ y p
  simp only [ramp] at p
  split at p
  · simp at p
    exact .inl (by unfold tips;omega)
  · split at p
    · simp at p
      rcases p with rfl|rfl
      · exact .inr ⟨⟨by omega,by omega⟩,by simp;omega⟩
      · exact .inl (by unfold tips;omega)
    · simp at p
      subst y
      exact .inr ⟨⟨by omega,by omega⟩,by simp;omega⟩

theorem separate (b : 2 < B) : Separate tips (arms d) (ramp B r) := by
  constructor
  · rintro _ l ⟨u,_⟩
    unfold tips at l
    omega
  · rintro x c n ⟨l,h⟩
    refine ⟨l,?_⟩
    rintro ⟨u,_⟩
    unfold tips at l
    omega

theorem way (b : 2 < B) (l : i < r) (a : c ≤ 2) :
    Path (ramp B r) (arms d) (B+i) c n ↔
    (c=0 ∧ n=i+1) ∨ (c=2 ∧ n=i+1+d) := by
  induction i generalizing n with
  | zero =>
    rw [branch (separate b) ⟨by omega,by omega⟩]
    have t : tips 0 := by unfold tips;omega
    have u : (ramp B r).parents (B+0) = [0] := by simp [ramp]
    simp only [u,List.mem_singleton,exists_eq_left,fromOld (separate b) t,arms,t,true_and]
    constructor
    · rintro (v|⟨j,p,h⟩) <;> omega
    · intro v
      exact .inr ⟨n-1,by omega,by omega⟩
  | succ i ih =>
    rw [branch (separate b) ⟨by omega,by omega⟩]
    have u : (ramp B r).parents (B+(i+1)) = [B+i] := by
      simp [ramp,← Nat.add_assoc,show B+i+1 ≠ B+r by omega,show B+i+1 ≠ B by omega]
    simp only [u,List.mem_singleton,exists_eq_left,ih (by omega)]
    constructor
    · rintro (v|⟨j,p,h⟩) <;> omega
    · intro v
      exact .inr ⟨n-1,by omega,by omega⟩

theorem top (b : 2 < B) (p : 0 < r) (a : c ≤ 2) :
    Path (ramp B r) (arms d) (B+r) c n ↔
    (c=0 ∧ n=r+1) ∨ (c=1 ∧ n=1) ∨ (c=2 ∧ (n=d+1 ∨ n=r+1+d)) := by
  rw [branch (separate b) ⟨by omega,by omega⟩]
  have ps : (ramp B r).parents (B+r) = [B+(r-1),1] := by
    simp [ramp,Nat.ne_of_gt p];omega
  have t : tips 1 := by unfold tips;omega
  rw [ps]
  simp only [List.mem_cons,List.not_mem_nil,or_false]
  constructor
  · rintro (u|⟨_,rfl|rfl,j,z,w⟩)
    · omega
    · have := (way b (by omega : r-1 < r) a).mp z
      omega
    · have := (fromOld (separate b) t).mp z
      unfold arms at this
      omega
  · intro h
    by_cases l : c=1 ∨ (c=2 ∧ n=d+1)
    · exact .inr ⟨1,.inr rfl,n-1,.old ⟨t,by omega⟩,by omega⟩
    exact .inr ⟨_,.inl rfl,n-1,(way b (by omega : r-1<r) a).mpr (by omega),by omega⟩

#print axioms top
end Arms
end Envelope
