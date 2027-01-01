import ConflictPlan
namespace Envelope
namespace Conflicts
open PairOracle FixedLoss
variable {Q R X I : Type} {m i j k n : Nat} {ps : List Pair} {xs ys : Word}
  {E : Nat → Nat → Prop} {D : Nat → Prop}

open Classes (Light thin)
theorem compress (d : xs.Nodup) (h : Live m E D xs ps) :
    ∃ k, Plan E D xs k ∧ k ≤ ps.length := by
  suffices aux : ∀ n, ∀ ps : List Pair, ps.length=n → ∀ xs : Word, xs.Nodup → Live m E D xs ps →
      ∃ k, Plan E D xs k ∧ k ≤ ps.length from aux _ ps rfl _ d h
  intro n
  induction n using Nat.strongRecOn with
  | ind n ih =>
    rintro ps rfl xs d h
    by_cases z : ∃ p ∈ ps, ∃ i ∈ Light xs ps, ∃ j ∈ Light xs ps, i≠j ∧
        Guaranteed.touched i p ∧ Guaranteed.touched j p
    · obtain ⟨p,r,i,v,j,w,e,b,c⟩ := z
      have f := Guaranteed.meeting ps m i j
      rw [ite_eq_left (show ∃ p ∈ ps, Guaranteed.touched i p ∧ Guaranteed.touched j p from
        ⟨p,r,b,c⟩)] at f
      simp only [Light,List.mem_filter,beq_iff_eq] at v w
      have a : ¬D i := by intro u;have := h.2.2 i v.1 u;omega
      have l : ¬D j := by intro u;have := h.2.2 j w.1 u;omega
      have x : ¬E i j := by intro u;have := h.2.1 i v.1 j w.1 u;omega
      have y : ¬E j i := by
        intro u
        have q := h.2.1 j w.1 i v.1 u
        rw [gapSymm] at q
        omega
      obtain ⟨us,vs,rfl⟩ := List.append_of_mem r
      obtain ⟨k,g,t⟩ := ih (us++vs).length (by simp) _ rfl _ ((d.erase i).erase j) (peel b c e d h)
      refine ⟨_,.step v.1 w.1 e a l x y g,?_⟩
      simp only [List.length_append,List.length_cons] at t ⊢;omega
    let b := fun i => hits i ps == 1
    have a (i) (r : i ∈ xs) (u : D i) : b i=false := by
      have := h.2.2 i r u
      simp [b];omega
    refine ⟨_,.stop b a,?_⟩
    have f := Guaranteed.bulk xs ps h.1
    have r := DirectSum.monotone xs (fun i => hits i ps)
      (fun i => (Promise.points ps).count i) (fun i _ => (unroll ps i).1)
    have t := DirectSum.disjoint xs (Promise.points ps) d
    rw [Promise.count] at t
    have u := thin d z
    unfold Light at u
    have := sizes xs b
    have last : (xs.filter (fun i => !b i)).length≠0 → 2≤ps.length := by
      intro y
      obtain ⟨i,p⟩ := List.exists_mem_of_ne_nil (xs.filter (fun i => !b i)) (List.ne_nil_of_length_pos (by omega))
      simp only [List.mem_filter,b,Bool.not_eq_true',beq_eq_false_iff_ne] at p
      have := h.1 i p.1
      have := (unroll ps i).2
      omega
    unfold width
    unfold b at *
    split <;> omega

#print axioms compress
end Conflicts
end Envelope
