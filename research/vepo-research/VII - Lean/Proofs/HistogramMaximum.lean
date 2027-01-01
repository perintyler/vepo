import HistogramPairs
namespace Envelope
namespace Histogram
open Classes FixedLoss
variable {α : Type} [DecidableEq α] {F : Nat → α} {xs : Word} {ys : List α}
  {i j n : Nat}

theorem thin (d : xs.Nodup) (h : ∀ i ∈ xs, ∀ j ∈ xs, F i=F j → i=j)
    (y : α) : (xs.map F).count y ≤ 1 := by
  induction xs with
  | nil => simp
  | cons i xs ih =>
    obtain ⟨u,v⟩ := List.nodup_cons.mp d
    rw [List.map_cons]
    by_cases g : F i=y
    · subst y
      have z : F i ∉ xs.map F := by
        intro t
        obtain ⟨j,r,s⟩ := List.mem_map.mp t
        have := h i (by simp) j (by simp [r]) s.symm
        grind
      rw [List.count_cons_self,List.count_eq_zero_of_not_mem z]
      omega
    rw [List.count_cons_of_ne g]
    exact ih v (by grind)

theorem total (l : Largest F xs n) (d : xs.Nodup)
    (a : ys.Nodup) (b : xs.map F ⊆ ys) : pairs (xs.map F) ys = n := by
  obtain ⟨z,w⟩ := l
  induction z with
  | @stop xs =>
    have h : ∀ i ∈ xs, ∀ j ∈ xs, F i=F j → i=j := by
      intro i u j v e
      apply Classical.byContradiction
      intro c
      have := w 1 (.step u v c e .stop)
      omega
    have f (y : α) : (xs.map F).count y / 2 = 0 := by have := thin d h y;omega
    simp [pairs,f]
    clear a b
    induction ys <;> simp_all
  | @step xs i j k p q u e _ ih =>
    rw [remove d p q u e a b]
    have g : (delete xs i j).map F ⊆ ys := by
      intro y r
      obtain ⟨x,t,rfl⟩ := List.mem_map.mp r
      exact b (List.mem_map_of_mem ((rest d).mp t).2.2)
    have z : ∀ r, Matching F (delete xs i j) r → r ≤ k :=
      fun r t => Nat.le_of_succ_le_succ (w _ (.step p q u e t))
    rw [ih ((d.erase i).erase j) g z]

theorem maximum (F : Nat → α) (d : xs.Nodup) :
    Largest F xs (pairs (xs.map F) (unique (xs.map F))) := by
  obtain ⟨n,t⟩ := existsLargest d F
  rw [total t d (once _) (fun _ v => keys.mpr v)]
  exact t

#print axioms maximum
end Histogram
end Envelope
