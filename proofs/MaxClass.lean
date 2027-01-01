import DuplicateLaw
namespace Envelope
namespace MaxKey
open Arms Copies
variable {w u v : Word} {H : Row} {x b : Nat} {I : Nat → Prop}

/-- No restrictions on the order in which additional inputs may occur. -/
def Class (H : Row) (I : Nat → Prop) (u w : Word) :=
  Over I w ∧ maxima H w = u

def Admits (H : Row) (I : Nat → Prop) (u : Word) (y : Nat) :=
  I y ∧ (y ∈ u ∨ ∃ x ∈ u, x ≠ y ∧ Reach H x y) ∧
    ∀ x ∈ u, y ≠ x → ¬ Reach H y x

def Covers (H : Row) (I : Nat → Prop) (u : Word) :=
  ∀ w, Class H I u w → Over (Admits H I u) w

theorem dedupSub (w : Word) : w.eraseDups.Sublist w := by
  suffices aux : ∀ n, ∀ v : Word, v.length=n → v.eraseDups.Sublist v from aux _ w rfl
  intro n
  induction n using Nat.strongRecOn with
  | ind n ih =>
    rintro v rfl
    cases v with
    | nil => exact List.Sublist.refl _
    | cons x xs =>
      rw [List.eraseDups_cons]
      apply List.Sublist.cons_cons
      exact (ih _ (Nat.lt_succ_of_le (List.length_filter_le ..)) _ rfl).trans
        List.filter_sublist

theorem members (a : Class H I u w) : u.Sublist w := by
  rw [← a.2]
  exact List.filter_sublist.trans (dedupSub w)

theorem permCost (e : v.Perm w) (H : Row) (b : Nat) :
    cost H v b = cost H w b := by
  induction e with
  | nil => rfl
  | cons _ _ ih =>
    simp only [cost,List.map_cons,List.sum_cons] at ih ⊢
    rw [ih]
  | swap =>
    simp only [cost,List.map_cons,List.sum_cons]
    omega
  | trans _ _ h g => exact h.trans g

theorem permPick (e : v.Perm w) : Picks H v b ↔ Picks H w b := by
  have mem (i : Nat) : Common H v i ↔ Common H w i :=
    ⟨fun h x t => h x (e.mem_iff.mpr t),fun h x t => h x (e.mem_iff.mp t)⟩
  by_cases l : 2 ≤ v.length
  · rw [pick l,pick (e.length_eq ▸ l)]
    simp only [mem,permCost e]
  have h : ¬ 2 ≤ w.length := e.length_eq ▸ l
  simp [Picks,h,l]

theorem extendMax (f : Free H u) (o : Over I u) (a : Over (Admits H I u) v) :
    Class H I u (u++v) := by
  classical
  constructor
  · intro x m
    rcases List.mem_append.mp m with h|h
    · exact o x h
    exact (a x h).1
  let keep := fun y => decide (∀ x ∈ u++v, x ≠ y → ¬ Reach H x y)
  have yes : ∀ y ∈ u, keep y = true := by
    intro y m
    apply decide_eq_true
    intro x h ne
    rcases List.mem_append.mp h with z|z
    · exact f.2 y m x z ne
    exact (a x z).2.2 y m ne
  have no : ∀ y ∈ (v.removeAll u).eraseDups, ¬ keep y = true := by
    intro y h t
    have m : y ∈ (u++v).eraseDups := by
      rw [List.eraseDups_append]
      exact List.mem_append_right _ h
    have nd := distinct (u++v)
    rw [List.eraseDups_append,List.nodup_append] at nd
    have out : y ∉ u := fun z => nd.2.2 y (List.mem_eraseDups.mpr z) y h rfl
    have inV := (List.mem_append.mp (List.mem_eraseDups.mp m)).resolve_left out
    obtain ⟨x,z,ne,r⟩ := (a y inV).2.1.resolve_left out
    exact of_decide_eq_true t x (List.mem_append_left _ z) ne r
  change ((u++v).eraseDups.filter keep) = u
  rw [List.eraseDups_append,Leaves.noDup f.1,List.filter_append,
    List.filter_eq_self.mpr yes,List.filter_eq_nil_iff.mpr no,List.append_nil]

#print axioms extendMax
end MaxKey
end Envelope
