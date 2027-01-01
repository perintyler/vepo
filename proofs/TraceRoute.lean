import FreeInputs
namespace Envelope
namespace Arms
variable {w : Word} {E : Extension} {x c d n M : Nat}

theorem order (l : Legal tips E) (s : Separate tips (arms d) E) :
    ∃ r : Nat → Nat, ∀ x, E.fresh x → ∀ y ∈ E.parents x, r y < r x := by
  classical
  obtain ⟨_,r,t⟩ := l
  refine ⟨fun i => if E.fresh i then r i+1 else 0,?_⟩
  intro x a y b
  rcases t x a y b with h|⟨h,g⟩
  · simp [s.1 y h,a]
  · simp [a,h,g]

theorem traceRoute {r : Nat → Nat}
    (o : ∀ x, E.fresh x → ∀ y ∈ E.parents x, r y < r x)
    (nc : c ≠ 2) (p : Path E (arms d) x c n) :
    r c ≤ r x ∧ ∃ u : Word, u.length=n ∧ u.Nodup ∧
      ∀ z ∈ u, E.fresh z ∧ r c < r z ∧ r z ≤ r x ∧ ∃ j, j<n ∧ Path E (arms d) x z j := by
  induction p with
  | old h =>
    obtain ⟨rfl,rfl⟩ := h.2.resolve_right (fun a => nc a.1)
    exact ⟨Nat.le_refl _,[],rfl,List.nodup_nil,by simp⟩
  | self => exact ⟨Nat.le_refl _,[],rfl,List.nodup_nil,by simp⟩
  | @step x y c n a b _ ih =>
    have lt := o x a y b
    obtain ⟨t,u,len,nd,spec⟩ := ih nc
    refine ⟨by omega,x::u,by simp [len],List.nodup_cons.mpr ⟨?_,nd⟩,?_⟩
    · intro m
      have := spec x m
      omega
    intro z m
    rcases List.mem_cons.mp m with rfl|h
    · exact ⟨a,by omega,Nat.le_refl _,0,by omega,.self a⟩
    obtain ⟨f,g,l,j,k,q⟩ := spec z h
    exact ⟨f,g,by omega,j+1,by omega,.step a b q⟩

theorem partitionSize (u v : Word) :
    (u.filter fun z => decide (z ∈ v)).length +
    (u.filter fun z => decide (z ∉ v)).length = u.length := by
  induction u with
  | nil => rfl
  | cons x xs ih =>
    by_cases h : x ∈ v <;> simp [h] at * <;> omega

theorem spare (f : Size E M) (t : w.Nodup) (a : Over E.fresh w) :
    ∃ u : Word, u.length + w.length ≤ M ∧
      ∀ z, E.fresh z → z ∉ w → z ∈ u := by
  obtain ⟨xs,l,q⟩ := f
  have le := t.length_le_of_subset (l₂:=xs.filter fun z => decide (z ∈ w))
    (fun z m => List.mem_filter.mpr ⟨q _ (a z m),decide_eq_true m⟩)
  have := partitionSize xs w
  exact ⟨xs.filter fun z => decide (z ∉ w),by omega,
    fun z g h => List.mem_filter.mpr ⟨q _ g,decide_eq_true h⟩⟩

#print axioms traceRoute
end Arms
end Envelope
