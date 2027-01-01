import RookLower
namespace Rook
variable {n i j k l : Nat} {bs cs : List Probe}

def solo (n : Nat) :=
  ((List.range (n-1)).map fun i => (i,n)) ++
    ((List.range (n-1)).map fun j => (n,j))

def diagonal (n : Nat) :=
  ((List.range n).map fun i => (i,i)) ++
    ((List.range (n/2)).map fun i => (2*i,2*i+1))

theorem soloWorks (n : Nat) : separates n (solo n) ∧ (solo n).length=2*n-2 := by
  refine ⟨?_,by simp [solo];omega⟩
  intro i j k l x y z w a
  have left (r) (b : r<n-1) := a (r,n) (List.mem_append_left _ (List.mem_map.mpr
    ⟨r,List.mem_range.mpr b,rfl⟩))
  have right (r) (b : r<n-1) := a (n,r) (List.mem_append_right _ (List.mem_map.mpr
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

theorem orient (y : j<n) (d : i<j) :
    ¬(∀ p∈diagonal n, seen p i j ↔ seen p j i) := by
  intro h
  have a : i/2<n/2 := by omega
  have b := h (2*(i/2),2*(i/2)+1) (List.mem_append_right _
    (List.mem_map.mpr ⟨_,List.mem_range.mpr a,rfl⟩))
  simp only [seen] at b
  omega

theorem jointWorks (n : Nat) :
    separates n (diagonal n) ∧ (diagonal n).length=3*n/2 := by
  refine ⟨?_,by simp [diagonal];omega⟩
  intro i j k l x y z w h
  have a (r) (b : r<n) := h (r,r) (List.mem_append_left _ (List.mem_map.mpr
    ⟨r,List.mem_range.mpr b,rfl⟩))
  simp only [seen] at a
  have := a i x
  have := a j y
  have := a k z
  have := a l w
  by_cases p : i=k ∧ j=l
  · exact p
  have e : k=j := by omega
  have f : l=i := by omega
  subst k;subst l
  rcases Nat.lt_or_gt_of_ne (show i≠j by omega) with d|d
  · exact False.elim (orient y d h)
  exact False.elim (orient x d (fun _ m => (h _ m).symm))

def make (n : Nat) := if 3≤n then diagonal n else solo n

theorem minimum (n : Nat) :
    separates n (make n) ∧ (make n).length=min (3*n/2) (2*n-2) ∧
      ∀ bs, separates n bs → (make n).length≤bs.length := by
  have z : separates n (make n) ∧ (make n).length=min (3*n/2) (2*n-2) := by
    unfold make
    split
    · exact ⟨(jointWorks n).1,by rw [(jointWorks n).2];omega⟩
    exact ⟨(soloWorks n).1,by rw [(soloWorks n).2];omega⟩
  exact ⟨z.1,z.2,fun _ h => z.2.symm ▸ lower h⟩

#print axioms minimum
end Rook
