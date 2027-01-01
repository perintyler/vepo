import RookBlank
namespace Rook
variable {M n i j k l : Nat} {bs cs : List Probe}

theorem transfer (h : grid M n bs) (a : active n M (flip bs)) :
    (light M n bs).length≤(heavy n M (flip bs)).length+1 := by
  have b : ∃ u, ∀ i j, i<M → j<n → aligned bs i j → j=u := by
    by_cases g : ∃ i j, i<M ∧ j<n ∧ aligned bs i j
    · obtain ⟨k,l,r,t,f⟩ := g
      exact ⟨l,fun i j x y p => (onePair h x y r t p f).2⟩
    exact ⟨0,fun i j x y p => False.elim (g ⟨i,j,x,y,p⟩)⟩
  obtain ⟨u,g⟩ := b
  change _≤(u::heavy n M (flip bs)).length
  apply place h
  intro i m
  obtain ⟨x,z⟩ := lightMem.mp m
  obtain ⟨j,y,r,t⟩ := leaf x z
  refine ⟨j,?_,y,r⟩
  by_cases l : 2≤(pay n M (flip bs)).count j
  · exact List.mem_cons_of_mem _ (heavyMem.mpr ⟨y,l⟩)
  have e := a j y
  obtain ⟨k,_,f,_⟩ := leaf y (show (pay n M (flip bs)).count j=1 by omega)
  have c : i=k := f (j,i) (List.mem_map.mpr ⟨_,t,rfl⟩) rfl
  subst k
  exact List.mem_cons.mpr (Or.inl (g i j x y ⟨r,f⟩))

theorem weights (p : 0<M) (q : 0<n) (h : grid M n bs) (a : active M n bs) :
    2*M+n≤(pay M n bs).length+(pay n M (flip bs)).length+1 := by
  obtain ⟨l,r⟩ := activeBound a
  by_cases b : active n M (flip bs)
  · have k := (activeBound b).1
    have g := transfer h b
    omega
  have k := blankBound p (transposed h) b
  have g := opposite h b
  omega

theorem lower (h : separates n bs) :
    min (3*n/2) (2*n-2)≤bs.length := by
  have v := budget n n bs
  by_cases p : 0<n
  · by_cases a : active n n bs
    · have := weights p p h a
      omega
    by_cases b : active n n (flip bs)
    · have g := weights p p (transposed h) b
      rw [twice] at g
      omega
    have g := blankBound p h a
    have r := blankBound p (transposed h) b
    omega
  omega

#print axioms lower
end Rook
