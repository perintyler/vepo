import ActiveRows
namespace Exterior
namespace Pivot
variable {n d m i j k : Nat} {x v r : Vec} {rows active rest : List Vec}

theorem equalDot {u v : Vec} (h : ∀ i, i<n → u i=v i) (x : Vec) :
    dot n u x = dot n v x := by
  induction n generalizing u v x with
  | zero => rfl
  | succ n ih =>
    have e : ∀ i, i<n → tail u i=tail v i := fun i t => h _ (by omega)
    rw [dot,dot,h 0 (by omega),ih e]

theorem orient (z : Vec) (e : z 0≠0) :
    ∃ u : Vec, 0<u 0 ∧ (∀ i, u i*u i=z i*z i) ∧
      ∀ (p : Vec) i, p 0*z i=p i*z 0 → p 0*u i=p i*u 0 := by
  by_cases a : 0 < z 0
  · exact ⟨z,a,fun _ => rfl,fun _ _ h => h⟩
  exact ⟨neg z,by unfold neg;omega,fun i => by unfold neg;grind,
    fun p i h => by simp [neg,Int.mul_neg,h]⟩

theorem smallRay {B : Int} (a : Covers (d+1) rows) (h : Feasible (d+1) rows x)
    (p : 0<x 0) (b : 0≤B) (g : ∀ r ∈ rows, Bounded (d+1) B r) :
    ∃ z : Vec, 0<z 0 ∧ Feasible (d+1) rows z ∧
      ∀ i, i<d+1 → 0 ≤ z i ∧ z i*z i ≤ ((d : Int)*B)^d := by
  obtain ⟨y,rs,F,P,T,G,E,L⟩ := vertex a h p
  obtain ⟨u,f,m,t⟩ := orient (cross (d+1) rs) E
  have eq (i) (l : i<d+1) : y 0*u i=y i*u 0 := by
    apply t
    have q := cramer y (unit 0) (unit i) rs (by omega) G
    rw [eval _ (Nat.zero_lt_succ d),eval _ l] at q
    exact q
  have c : Feasible (d+1) rows u := by
    intro r k
    have z : dot (d+1) (scale (y 0) u) r = dot (d+1) (scale (u 0) y) r :=
      equalDot (fun i l => (eq i l).trans (Int.mul_comm ..)) r
    rw [dotScale,dotScale] at z
    apply Int.le_of_mul_le_mul_left _ P
    rw [Int.mul_zero,z]
    exact Int.mul_nonneg (Int.le_of_lt f) (F _ k)
  refine ⟨u,f,c,fun i l => ⟨?_,?_⟩⟩
  · exact (eval u l) ▸ c _ (a _ l)
  rw [m]
  have := cofactorBound (rs:=rs) l (fun _ q => g _ (T q)) b
  simpa [L] using this

#print axioms smallRay

end Pivot
end Exterior
