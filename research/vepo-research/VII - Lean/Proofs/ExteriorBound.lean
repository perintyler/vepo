import ExteriorBasis
namespace Exterior
variable {n d m i j k : Nat}

def Bounded (n : Nat) (B : Int) (x : Vec) := ∀ i, i<n → x i*x i ≤ B
def erase (i : Nat) (x : Vec) := plus x (scale (-x i) (unit i))

variable {B : Int} {x : Vec} {rs : List Vec}

theorem norm (h : Bounded n B x) : dot n x x ≤ n*B := by
  induction n generalizing x with
  | zero => simp [dot]
  | succ n ih =>
    have t := h 0 (by omega)
    have g := ih (x:=tail x) (fun i a => h (i+1) (by omega))
    rw [dot,Int.natCast_add,Int.natCast_one,Int.add_mul,Int.one_mul];omega

theorem reduced (h : Bounded n B x) (l : i<n) (e : x i=0) :
    dot n x x ≤ ((n : Int)-1)*B := by
  induction n generalizing x i with
  | zero => omega
  | succ n ih =>
    have t := h 0 (by omega)
    have g : Bounded n B (tail x) := fun j a => h (j+1) (by omega)
    rw [dot,Int.natCast_add,Int.natCast_one,Int.add_sub_cancel]
    cases i with
    | zero => rw [e,Int.zero_mul,Int.zero_add];exact norm g
    | succ i =>
      have := ih g (i:=i) (by omega) e
      rw [Int.sub_mul,Int.one_mul] at this
      omega

theorem projected (h : Bounded n B x) (l : i<n) :
    dot n (erase i x) (erase i x) ≤ ((n : Int)-1)*B := by
  have e : erase i x i=0 := by simp [erase,plus,scale,unit];omega
  refine reduced ?_ l e
  intro j a
  by_cases f : j=i
  · subst j;rw [e,Int.zero_mul]
    exact Int.le_trans (square _) (h i l)
  simpa [erase,plus,scale,unit,f] using h j a

theorem project (n i : Nat) (rs : List Vec) :
    blade n (unit i :: rs.map (erase i)) = blade n (unit i :: rs) := by
  induction rs with
  | nil => rfl
  | cons x xs ih =>
    rw [List.map_cons,blade,blade,swap,← blade,ih,erase,wedgePlus,wedgeLinear]
    rw [blade,repeated]
    rw [blade,blade,swap n (unit i) x]
    funext j;simp [neg,plus,scale,zero]

theorem productBound (b : 0 ≤ B) (h : ∀ x ∈ rs, dot n x x ≤ B) :
    product n rs ≤ B^rs.length := by
  induction rs with
  | nil => simp [product]
  | cons x xs ih =>
    have e := ih (fun _ m => h _ (List.mem_cons_of_mem _ m))
    rw [product,List.length_cons,Int.pow_succ,Int.mul_comm (B^_)]
    exact Int.le_trans (Int.mul_le_mul_of_nonneg_left e (positiveDot n x))
      (Int.mul_le_mul_of_nonneg_right (h x (by simp)) (Int.pow_nonneg b))

theorem cofactorBound (l : i<n) (h : ∀ x ∈ rs, Bounded n B x) (b : 0≤B) :
    cross n rs i * cross n rs i ≤ (((n : Int)-1)*B)^rs.length := by
  have f : 0 ≤ ((n : Int)-1)*B := Int.mul_nonneg (by omega) b
  have u : dot n (unit i) (unit i) = 1 := by rw [eval _ l];simp [unit]
  have y := hadamard n (unit i :: rs.map (erase i))
  rw [product,u,Int.one_mul,det,project] at y
  have g : ∀ z ∈ rs.map (erase i), dot n z z ≤ ((n : Int)-1)*B := by
    intro z t
    obtain ⟨x,p,rfl⟩ := List.mem_map.mp t
    exact projected (h x p) l
  have t := productBound f g
  rw [List.length_map] at t
  exact Int.le_trans y t

#print axioms cofactorBound

end Exterior
