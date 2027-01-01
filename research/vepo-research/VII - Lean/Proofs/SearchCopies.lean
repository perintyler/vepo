import SearchRetry
namespace Comparator
namespace Search
open Transcript
variable {Q R S A B : Type} {m n b k e lo : Nat} {ds : List Nat}

def survives (ds : List Nat) (e : Nat) (qs : List (Grid ds)) :=
  ∀ lost kept, (lost ++ kept).Perm qs → lost.length≤e → recovers ds kept

theorem copies [DecidableEq (Grid ds)] (qs : List (Grid ds)) :
    survives ds e qs ↔ ∀ y∈batch ds, e<qs.count y := by
  constructor
  · intro h y m
    apply Nat.lt_of_not_ge
    intro v
    rw [List.count_eq_countP,List.countP_eq_length_filter] at v
    have a := (forced _).mp (h _ _ (List.filter_append_perm (fun x => x==y) qs) v) m
    simp at a
  intro r lost kept p b
  apply (forced _).mpr
  intro y m
  have d := p.count_eq y
  rw [List.count_append] at d
  have := r y m
  have := List.count_le_length (a:=y) (l:=lost)
  exact List.count_pos_iff.mp (by omega)

theorem multiplicity [DecidableEq Q] {xs ys : List Q}
    (d : xs.Nodup) (h : ∀ x∈xs, e<ys.count x) : xs.length*(e+1)≤ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons z xs ih =>
    obtain ⟨a,b⟩ := List.nodup_cons.mp d
    have l := h z (by simp)
    rw [List.count_eq_countP,List.countP_eq_length_filter] at l
    have q := (List.filter_append_perm (fun x => x==z) ys).length_eq
    rw [List.length_append] at q
    have p := ih (ys:=ys.filter fun x => !(x==z)) b (by
      intro x m
      have n : x≠z := by rintro rfl;contradiction
      rw [List.count_filter (by simp [n])]
      exact h x (by simp [m]))
    rw [List.length_cons,Nat.succ_mul]
    omega

def copiesOf (e : Nat) (xs : List Q) := xs.flatMap (List.replicate (e+1))

theorem repeats [DecidableEq Q] (xs : List Q) (e : Nat) :
    (copiesOf e xs).length=xs.length*(e+1) ∧
    ∀ x∈xs, e<(copiesOf e xs).count x := by
  induction xs with
  | nil => simp [copiesOf]
  | cons x xs ih =>
    change (List.replicate (e+1) x ++ copiesOf e xs).length=_ ∧ _
    constructor
    · rw [List.length_append,List.length_replicate,ih.1,List.length_cons,Nat.succ_mul,Nat.add_comm]
    intro y m
    change e<(List.replicate (e+1) x ++ copiesOf e xs).count y
    rw [List.count_append]
    rcases List.mem_cons.mp m with rfl|g
    · rw [List.count_replicate_self];omega
    have := ih.2 y g
    omega

theorem fixedErasures (ds : List Nat) (e k : Nat) :
    (∃ qs, survives ds e qs ∧ qs.length≤k) ↔ ds.sum*(e+1)≤k := by
  classical
  have d : (batch ds).Nodup := List.Pairwise.imp (fun v p => v (congrArg _ p))
    (List.pairwise_map.mp (good ds).2.2.2)
  rw [← size ds]
  constructor
  · rintro ⟨qs,h,l⟩
    exact Nat.le_trans (multiplicity d ((copies qs).mp h)) l
  intro p
  obtain ⟨l,r⟩ := repeats (batch ds) e
  exact ⟨_,(copies _).mpr r,by rw [l];exact p⟩

#print axioms fixedErasures
end Search
end Comparator
