import RecoverPrefix
namespace Envelope
namespace Prefix
open Copies MaxKey
variable {H : Row} {I : Nat → Prop} {E : Extension} {u v w : Word}

theorem filterDedup (f : Nat → Bool) (w : Word) :
    w.eraseDups.filter f = (w.filter f).eraseDups := by
  suffices aux : ∀ n, ∀ v : Word, v.length=n →
      v.eraseDups.filter f = (v.filter f).eraseDups from aux _ w rfl
  intro n
  induction n using Nat.strongRecOn with
  | ind n ih =>
    rintro v rfl
    cases v with
    | nil => rfl
    | cons x xs =>
      let t := fun y : Nat => !(y == x)
      have a := ih _ (Nat.lt_succ_of_le (List.length_filter_le t xs)) _ rfl
      rw [List.eraseDups_cons]
      change (x::(xs.filter t).eraseDups).filter f = _
      cases z : f x
      · have eq : (xs.filter t).filter f = xs.filter f := by
          rw [List.filter_filter]
          apply List.filter_congr
          intro y _
          by_cases h : y=x
          · simp [h,z]
          simp [t,h]
        simp only [List.filter_cons,z,Bool.false_eq_true,↓reduceIte,a,eq]
      · have eq : (xs.filter t).filter f = (xs.filter f).filter t := by
          simp [List.filter_filter,Bool.and_comm]
        simp only [List.filter_cons,z,↓reduceIte,a,eq]
        rw [List.eraseDups_cons]

def Survives (H : Row) (u : Word) (y : Nat) :=
  ∀ x ∈ u, x ≠ y → ¬ Reach H x y

open Classical in
noncomputable def keep (H : Row) (u : Word) (y : Nat) :=
  decide (Survives H u y)

theorem keeps (H : Row) (u : Word) (y : Nat) :
    keep H u y = true ↔ Survives H u y := by simp [keep]

theorem maxForm (H : Row) (u : Word) :
    maxima H u = (u.filter (keep H u)).eraseDups := by
  classical
  rw [← filterDedup]
  apply List.filter_congr
  intro x _
  rw [Bool.eq_iff_iff,keeps,decide_eq_true_eq]
  rfl

theorem noRemoved (s : Separate I H E) (o : Over I u) (w : Word) :
    let f := keep (Path E H) (u++w)
    (u.filter f).eraseDups = ((maxima H u).filter f).eraseDups := by
  intro f
  have cut : (u.filter (keep H u)).filter f = u.filter f := by
    rw [List.filter_filter]
    apply List.filter_congr
    intro y _
    rw [Bool.eq_iff_iff,Bool.and_eq_true]
    refine ⟨And.left,fun t => ⟨t,(keeps ..).mpr ?_⟩⟩
    intro x m ne r
    exact (keeps ..).mp t x (List.mem_append_left _ m) ne ((visible s (o _ m)).mpr r)
  rw [maxForm,filterDedup,cut,Leaves.noDup (Arms.distinct _)]

theorem survives (s : Separate I H E) (o : Over I u) (r : Strict H I)
    {y : Nat} (iy : I y ∨ E.fresh y) :
    Survives (Path E H) u y ↔ Survives (Path E H) (maxima H u) y := by
  have a : Class H I (maxima H u) u := ⟨o,rfl⟩
  have sub := (members a).subset
  refine ⟨fun h x m => h x (sub m),?_⟩
  intro h x m ne t
  obtain ⟨k,p⟩ := (visible s (o _ m)).mp t
  have yold := iy.resolve_right (s.2 _ _ _ p).2
  rcases (covers r _ _ a x m).2.1 with l|⟨z,g,b,q⟩
  · exact h x l ne t
  have zt := r z x y (o _ (sub g)) (o _ m) yold ⟨b,q⟩ ⟨ne,k,p⟩
  exact h z g zt.1 ((visible s (o _ (sub g))).mpr zt.2)

#print axioms noRemoved
end Prefix
end Envelope
