import FreeInputs
namespace Envelope
namespace Copies
variable {H : Row} {w v : Word} {x c n k : Nat}

def Common (H : Row) (w : Word) (c : Nat) := ∀ x ∈ w, Reach H x c

open Classical in
noncomputable def dist (H : Row) (x c : Nat) :=
  if h : Reach H x c then (least h).choose else 0
noncomputable def cost (H : Row) (w : Word) (c : Nat) :=
  (w.map (fun x => dist H x c)).sum

theorem shortest (p : Reach H x c) :
    H x c (dist H x c) ∧ ∀ j, H x c j → dist H x c ≤ j := by
  unfold dist
  rw [dite_eq_left p]
  exact (least p).choose_spec

theorem realize (a : Common H w c) : Sum H w c (cost H w c) := by
  induction w with
  | nil => rfl
  | cons x w ih =>
    exact ⟨_,_,(shortest (a x (by simp))).1,ih (fun y m => a y (List.mem_cons_of_mem _ m)),rfl⟩

theorem lower (p : Sum H w c n) : cost H w c ≤ n := by
  induction w generalizing n with
  | nil => exact Nat.zero_le _
  | cons x w ih =>
    obtain ⟨i,j,t,s,rfl⟩ := p
    exact Nat.add_le_add ((shortest ⟨i,t⟩).2 i t) (ih s)

theorem common (p : Sum H w c n) : Common H w c := fun _ m => Arms.reachable p m

theorem pick (l : 2 ≤ w.length) : Picks H w c ↔
    Common H w c ∧ ∀ i, Common H w i → Before (cost H w c) c (cost H w i) i := by
  constructor
  · rintro ⟨_,n,b⟩
    refine ⟨common b.1,fun i h => ?_⟩
    have := lower b.1
    have e := b.2 _ _ (realize h)
    unfold Before at *
    omega
  rintro ⟨a,f⟩
  refine ⟨l,_,realize a,fun j m t => ?_⟩
  have := lower t
  have e := f j (common t)
  unfold Before at *
  omega

theorem eligible (s : v ⊆ w) : Common H (w++v) c ↔ Common H w c := by
  refine ⟨fun h x m => h x (List.mem_append_left _ m),fun h x m => ?_⟩
  exact h x ((List.mem_append.mp m).elim id (fun z => s z))

theorem added (H : Row) (w v : Word) (c : Nat) :
    cost H (w++v) c = cost H w c + cost H v c := by simp [cost]

theorem many (H : Row) (x c k : Nat) :
    cost H (List.replicate k x) c = k*dist H x c := by
  induction k with
  | zero => simp [cost]
  | succ k ih =>
    rw [List.replicate_succ,Nat.succ_mul,Nat.add_comm,← ih]
    rfl

theorem repeats (h : x ∈ w) : List.replicate k x ⊆ w := by
  intro y m
  exact (List.mem_replicate.mp m).2.symm ▸ h

theorem sameMax (H : Row) (s : v ⊆ w) : maxima H (w++v) = maxima H w := by
  classical
  have sub : w++v ⊆ w := List.append_subset.mpr ⟨fun _ a => a,s⟩
  have t := Arms.distinct (w++v)
  rw [List.eraseDups_append,List.nodup_append] at t
  have z : (v.removeAll w).eraseDups = [] := by
    apply List.eq_nil_iff_forall_not_mem.mpr
    intro x m
    have h : x ∈ (w++v).eraseDups := by
      rw [List.eraseDups_append]
      exact List.mem_append_right _ m
    exact t.2.2 x (List.mem_eraseDups.mpr (sub (List.mem_eraseDups.mp h))) x m rfl
  unfold maxima
  rw [List.eraseDups_append,z,List.append_nil]
  apply List.filter_congr
  intro y _
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq]
  exact ⟨fun h x m => h x (List.mem_append_left _ m),fun h x m => h x (sub m)⟩

#print axioms pick
#print axioms sameMax
end Copies
end Envelope
