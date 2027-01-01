import ReducedSharp
namespace Envelope
namespace Arms

def Multi (E : Extension) (x : Nat) :=
  ∃ y ∈ E.parents x, ∃ z ∈ E.parents x, y ≠ z
def Forks (E : Extension) (q : Nat) :=
  ∃ xs : Word, xs.length ≤ q ∧ ∀ x, E.fresh x → Multi E x → x ∈ xs

open Classical in
noncomputable def forksIn (E : Extension) (w : Word) :=
  w.filter (fun x => decide (Multi E x))

variable {E : Extension} {w : Word} {x c n m d e q : Nat}

theorem forkSplit (a : Forks E q) (nd : w.Nodup) (f : Over E.fresh w) :
    (forksIn E w).length ≤ q ∧
    ((forksIn E w).length < q ∨ ∀ x, E.fresh x → Multi E x → x ∈ w) := by
  classical
  obtain ⟨xs,l,t⟩ := a
  have n : (forksIn E w).Nodup := nd.sublist List.filter_sublist
  have s : forksIn E w ⊆ xs := by
    intro x h
    obtain ⟨m,b⟩ := List.mem_filter.mp h
    exact t x (f x m) (of_decide_eq_true b)
  have u := n.length_le_of_subset s
  refine ⟨by omega,?_⟩
  by_cases e : (forksIn E w).length < q
  · exact .inl e
  refine .inr (fun x g b => ?_)
  apply Classical.byContradiction
  intro no
  have h : x ∉ forksIn E w := fun i => no (List.mem_filter.mp i).1
  have v := (List.nodup_cons.mpr ⟨h,n⟩).length_le_of_subset (l₂:=xs) (by
    intro y m
    rcases List.mem_cons.mp m with rfl|i
    · exact t _ g b
    exact s i)
  rw [List.length_cons] at v
  omega

theorem solo (t : Separate tips (arms e) E) (nc : c ≠ 2)
    (p : Path E (arms d) x c n) (r : Path E (arms e) x 2 m)
    (nofork : ∀ z, E.fresh z → Reach (Path E (arms d)) x z → ¬ Multi E z) :
    n+e ≤ m := by
  induction p generalizing m with
  | old h =>
    obtain ⟨rfl,rfl⟩ := h.2.resolve_right (fun a => nc a.1)
    have := (price t r rfl).1
    omega
  | self =>
    have := (price t r rfl).1
    omega
  | @step x y c n a b _ ih =>
    rcases (branch t a).mp r with h|⟨z,g,k,u,rfl⟩
    · exact False.elim (outside t (h.1.symm ▸ a))
    have same : y=z := Classical.byContradiction (fun ne =>
      nofork _ a ⟨0,.self a⟩ ⟨_,b,_,g,ne⟩)
    subst z
    have l := ih nc u (fun v f ⟨i,w⟩ => nofork v f ⟨_,.step a b w⟩)
    omega

theorem unaryStep (t : Separate tips (arms e) E) (nc : c ≠ 2)
    (p : Path E (arms d) x c n) (r : Path E (arms e) x 2 m)
    (nx : ¬ Multi E x) : n ≤ 1 ∨ e+2 ≤ m := by
  cases p with
  | old h =>
    have := h.2.resolve_right (fun a => nc a.1)
    omega
  | self => omega
  | @step x y c n a b u =>
    rcases (branch t a).mp r with h|⟨z,g,k,v,rfl⟩
    · exact False.elim (outside t (h.1.symm ▸ a))
    have same : y=z := Classical.byContradiction (fun ne => nx ⟨_,b,_,g,ne⟩)
    subst z
    by_cases f : E.fresh y
    · have := (price t v rfl).2 f
      omega
    cases u with
    | old h =>
      have := h.2.resolve_right (fun a => nc a.1)
      omega
    | self | step => contradiction

#print axioms solo
#print axioms unaryStep
end Arms
end Envelope
