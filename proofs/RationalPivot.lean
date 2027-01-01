import ExteriorBound
namespace Exterior
namespace Pivot
variable {n d m i j k : Nat} {x v r : Vec} {rows : List Vec}

def Feasible (n : Nat) (rows : List Vec) (x : Vec) :=
  ∀ y ∈ rows, 0 ≤ dot n x y

def Covers (n : Nat) (rows : List Vec) := ∀ i, i<n → unit i ∈ rows

theorem chain {a b c u v w : Int} (p : a*v ≤ b*u) (q : b*w ≤ c*v)
    (hu : 0<u) (hv : 0<v) (hw : 0<w) : a*w ≤ c*u := by
  apply Int.le_of_mul_le_mul_left _ hv
  have f := Int.mul_le_mul_of_nonneg_right p (Int.le_of_lt hw)
  have g := Int.mul_le_mul_of_nonneg_right q (Int.le_of_lt hu)
  calc
    _ = a*v*w := by grind
    _ ≤ b*u*w := f
    _ = b*w*u := by grind
    _ ≤ c*v*u := g
    _ = _ := by grind

theorem minimum (A D : Vec → Int) (s : List Vec)
    (e : ∃ r ∈ s, 0 < D r) :
    ∃ r ∈ s, 0<D r ∧ ∀ z ∈ s, 0<D z → A r * D z ≤ A z * D r := by
  induction s with
  | nil => simp at e
  | cons x s ih =>
    by_cases y : ∃ r ∈ s, 0<D r
    · obtain ⟨r,m,h,f⟩ := ih y
      by_cases t : 0<D x ∧ A x * D r ≤ A r * D x
      · refine ⟨x,by simp,t.1,fun z l p => ?_⟩
        rcases List.mem_cons.mp l with rfl|l
        · exact Int.le_refl _
        exact chain t.2 (f z l p) t.1 h p
      refine ⟨r,List.mem_cons_of_mem _ m,h,fun z l p => ?_⟩
      rcases List.mem_cons.mp l with rfl|l
      · omega
      exact f z l p
    obtain ⟨r,m,h⟩ := e
    have g : r=x := (List.mem_cons.mp m).resolve_right (fun a => y ⟨_,a,h⟩)
    subst r
    refine ⟨x,m,h,fun z l p => ?_⟩
    have w : z=x := (List.mem_cons.mp l).resolve_right (fun a => y ⟨_,a,p⟩)
    rw [w];exact Int.le_refl _

def next (n : Nat) (x v r : Vec) :=
  plus (scale (-dot n v r) x) (scale (dot n x r) v)

theorem atNext (n) (x v r z) :
    dot n (next n x v r) z = -(dot n v r) * dot n x z + dot n x r * dot n v z := by
  rw [next,dotPlus,dotScale,dotScale]

theorem step (h : Feasible n rows x) (p : 0<x 0) (g : v 0=0)
    (t : ∃ y ∈ rows, dot n v y < 0) :
    ∃ r ∈ rows, dot n v r < 0 ∧ Feasible n rows (next n x v r) ∧
      0 < next n x v r 0 ∧ dot n (next n x v r) r = 0 := by
  obtain ⟨y,m,z⟩ := t
  obtain ⟨r,a,b,c⟩ := minimum (dot n x) (fun y => -dot n v y) rows ⟨y,m,by omega⟩
  refine ⟨r,a,by omega,?_,?_,?_⟩
  · intro u k
    rw [atNext]
    by_cases l : 0 < -dot n v u
    · have := c u k l
      simp only [Int.mul_neg,Int.mul_comm] at *
      omega
    exact Int.add_nonneg (Int.mul_nonneg (by omega) (h u k)) (Int.mul_nonneg (h r a) (by omega))
  · simp only [next,plus,scale,g,Int.mul_zero,Int.add_zero]
    exact Int.mul_pos b p
  rw [atNext];grind

#print axioms step
end Pivot
end Exterior
