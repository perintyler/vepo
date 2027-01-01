import PrivateArms
import Offset
namespace Envelope
namespace Arms

def Free (H : Row) (w : Word) :=
  w.Nodup ∧ ∀ y ∈ w, ∀ x ∈ w, x ≠ y → ¬ Reach H x y

variable {w : Word} {H : Row} {x c d n : Nat} {E : Extension}

theorem distinct (w : Word) : w.eraseDups.Nodup := by
  suffices aux : ∀ n, ∀ u : Word, u.length = n → u.eraseDups.Nodup from aux _ w rfl
  intro n
  induction n using Nat.strongRecOn with
  | ind n ih =>
    rintro w rfl
    cases w with
    | nil => exact List.nodup_nil
    | cons x xs =>
      rw [List.eraseDups_cons,List.nodup_cons]
      constructor
      · simp
      · exact ih _ (Nat.lt_succ_of_le (List.length_filter_le ..)) _ rfl

theorem freeMax (H : Row) (w : Word) : Free H (maxima H w) := by
  classical
  refine ⟨(distinct w).sublist (List.filter_sublist),?_⟩
  intro y a x b ne
  exact of_decide_eq_true (List.mem_filter.mp a).2 x
    (List.mem_eraseDups.mp (List.mem_filter.mp b).1) ne

theorem fixedMax (f : Free H w) : maxima H w = w := by
  classical
  unfold maxima
  rw [Leaves.noDup f.1]
  exact List.filter_eq_self.mpr (fun y h => decide_eq_true (f.2 y h))

theorem reachable (p : Sum H w c n) (m : x ∈ w) : Reach H x c := by
  induction w generalizing n with
  | nil => contradiction
  | cons _ _ ih =>
    obtain ⟨_,_,r,t,_⟩ := p
    rcases List.mem_cons.mp m with rfl|h
    · exact ⟨_,r⟩
    exact ih t h

theorem offWord (f : Free H w) (h : 2 ≤ w.length) (p : Sum H w c n) :
    c ∉ w := by
  intro m
  have sub : w ⊆ [c] := by
    intro y b
    exact List.mem_singleton.mpr (Classical.byContradiction
      (fun ne => f.2 c m y b ne (reachable p b)))
  have := f.1.length_le_of_subset sub
  simp at this
  omega

theorem inputs (nc : c ≠ 2) (f : Free (Path E (arms d)) w) (h : 2 ≤ w.length)
    (p : Sum (Path E (arms d)) w c n) : Over E.fresh w := by
  intro x m
  obtain ⟨_,r⟩ := reachable p m
  cases r with
  | old u =>
    have eq := (u.2.resolve_right (fun t => nc t.1)).1
    exact False.elim (offWord f h p (eq.symm ▸ m))
  | self a | step a => exact a

#print axioms freeMax
end Arms
end Envelope
