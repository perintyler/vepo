import RookCharge
namespace Rook
variable {M n i j k l : Nat} {bs cs : List Probe}

theorem blank (a : ¬active M n bs) : ∃ i, i<M ∧ (pay M n bs).count i=0 := by
  apply Classical.byContradiction
  intro e
  exact a (fun i m => Nat.pos_of_ne_zero fun z => e ⟨i,m,z⟩)

theorem nonblank (u : 0<n) (h : grid M n bs) (v : i<M) (z : (pay M n bs).count i=0)
    (x : k<M) (p : k≠i) : 2≤(pay M n bs).count k := by
  by_cases r : (pay M n bs).count k=0
  · exact False.elim (p (single h x u v (untested x r 0) (untested v z 0)))
  by_cases m : (pay M n bs).count k=1
  · obtain ⟨j,y,b,_⟩ := leaf x m
    exact False.elim (p (single h x y v b (untested v z j)))
  omega

theorem blankBound (u : 0<n) (h : grid M n bs) (a : ¬active M n bs) :
    2*M≤(pay M n bs).length+2 := by
  obtain ⟨i,x,z⟩ := blank a
  let xs := (List.range M).erase i
  have r : xs.Nodup := List.nodup_range.erase _
  have d (k) (m : k∈xs) : 2≤(pay M n bs).count k :=
    nonblank u h x z (List.mem_range.mp (List.erase_subset m))
      (by rintro rfl;exact List.nodup_range.not_mem_erase m)
  have e := charge (ys:=pay M n bs) r (fun k m => Nat.lt_of_lt_of_le (by decide) (d k m))
  have b : (xs.filter fun j => decide (2≤(pay M n bs).count j))=xs :=
    List.filter_eq_self.mpr (fun j m => decide_eq_true (d j m))
  rw [b] at e
  have t : xs.length=M-1 := by simp [xs,List.length_erase_of_mem (List.mem_range.mpr x)]
  omega

theorem place (h : grid M n bs) {ys : List Nat}
    (k : ∀ i∈light M n bs, ∃ j∈ys, j<n ∧ localTo bs i j) :
    (light M n bs).length≤ys.length := by
  apply inject (fun i j => j<n ∧ localTo bs i j) (List.nodup_range.filter _) k
  intro i u l v j _ a b
  exact single h (lightMem.mp u).1 a.1 (lightMem.mp v).1 a.2 b.2

theorem opposite (h : grid M n bs) (a : ¬active n M (flip bs)) :
    (light M n bs).length≤n-1 := by
  obtain ⟨i,x,z⟩ := blank a
  have e : ((List.range n).erase i).length=n-1 := by
    rw [List.length_erase_of_mem (List.mem_range.mpr x),List.length_range]
  rw [← e]
  apply place h
  intro k m
  obtain ⟨g,b⟩ := lightMem.mp m
  obtain ⟨j,y,r,t⟩ := leaf g b
  have u : j≠i := by
    rintro rfl
    have p : j∈pay n M (flip bs) := List.mem_flatMap.mpr
      ⟨(j,k),List.mem_map.mpr ⟨_,t,rfl⟩,by simp [fee,g,y]⟩
    exact List.count_eq_zero.mp z p
  exact ⟨j,(List.mem_erase_of_ne u).mpr (List.mem_range.mpr y),y,r⟩

#print axioms opposite
end Rook
