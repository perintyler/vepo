import RookThin
namespace Rook
variable {M n i j k l : Nat} {bs cs : List Probe}

def price (M n : Nat) := min (M+n-2) (M+n/2)

theorem necessary (p : 0<M) (q : 0<n) (h : grid M n bs) : price M n≤bs.length := by
  have v := budget M n bs
  unfold price
  by_cases a : active M n bs
  · have := weights p q h a
    omega
  have l := blankBound q h a
  by_cases b : active n M (flip bs)
  · have r := (activeBound b).1
    by_cases g : 0<(heavy n M (flip bs)).length
    · omega
    have t : thin M n bs := by
      intro j y
      have := b j y
      have k : ¬2≤(pay n M (flip bs)).count j :=
        fun z => g (List.length_pos_of_mem (heavyMem.mpr ⟨y,z⟩))
      omega
    have := allLight q h t a
    omega
  have r := blankBound p (transposed h) b
  omega

def axes (M n : Nat) :=
  ((List.range (M-1)).map fun i => (i,n)) ++
    ((List.range (n-1)).map fun j => (M,j))

theorem axisWorks (p : 0<M) (q : 0<n) :
    grid M n (axes M n) ∧ (axes M n).length=M+n-2 := by
  refine ⟨?_,by simp [axes];omega⟩
  intro i j k l x y z w a
  have left (r) (b : r<M-1) := a (r,n) (List.mem_append_left _ (List.mem_map.mpr
    ⟨r,List.mem_range.mpr b,rfl⟩))
  have right (r) (b : r<n-1) := a (M,r) (List.mem_append_right _ (List.mem_map.mpr
    ⟨r,List.mem_range.mpr b,rfl⟩))
  simp only [seen] at left right
  constructor
  · rcases Nat.lt_trichotomy i k with d|d|d
    · have := left i (by omega);omega
    · exact d
    have := left k (by omega);omega
  rcases Nat.lt_trichotomy j l with d|d|d
  · have := right j (by omega);omega
  · exact d
  have := right l (by omega);omega

def wide (M n : Nat) :=
  diagonal n ++ ((List.range' n (M-n)).map fun i => (i,n))

theorem wideWorks (s : n≤M) : grid M n (wide M n) ∧ (wide M n).length=M+n/2 := by
  refine ⟨?_,by simp [wide,(jointWorks n).2];omega⟩
  intro i j k l x y z w a
  have edge (r) (g : n≤r) (b : r<M) := a (r,n) (List.mem_append_right _ (List.mem_map.mpr
    ⟨r,List.mem_range'.mpr ⟨r-n,by omega,by omega⟩,rfl⟩))
  have diag := a (j,j) (List.mem_append_left _ (List.mem_append_left _ (List.mem_map.mpr
    ⟨j,List.mem_range.mpr y,rfl⟩)))
  simp only [seen] at edge diag
  by_cases u : n≤i
  · have eq : i=k := ((edge i u x).mp (Or.inl rfl)).resolve_right (by omega)
    exact ⟨eq,(diag.mp (Or.inr trivial)).resolve_left (by omega)⟩
  by_cases v : n≤k
  · have eq : k=i := ((edge k v z).mpr (Or.inl rfl)).resolve_right (by omega)
    omega
  exact (jointWorks n).1 _ _ _ _ (by omega : i<n) y (by omega : k<n) w
    (fun p m => a _ (List.mem_append_left _ m))

def construct (M n : Nat) := if 3≤n then wide M n else axes M n

theorem best (q : 0<n) (s : n≤M) : grid M n (construct M n) ∧
    (construct M n).length=price M n ∧
    ∀ bs, grid M n bs → (construct M n).length≤bs.length := by
  have p : 0<M := by omega
  have z : grid M n (construct M n) ∧ (construct M n).length=price M n := by
    unfold construct price
    split
    · exact ⟨(wideWorks s).1,by rw [(wideWorks s).2];omega⟩
    exact ⟨(axisWorks p q).1,by rw [(axisWorks p q).2];omega⟩
  exact ⟨z.1,z.2,fun _ h => z.2.symm ▸ necessary p q h⟩

#print axioms best
end Rook
