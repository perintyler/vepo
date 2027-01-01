import RationalPivot
namespace Exterior
namespace Pivot
variable {n d m i j k : Nat} {x v r : Vec} {rows active rest : List Vec}

theorem vanishes (h : ∀ i, i<n → v i=0) (x : Vec) : dot n v x=0 := by
  induction n generalizing v x with
  | zero => rfl
  | succ n ih =>
    have e : ∀ i, i<n → tail v i=0 := fun _ l => h _ (by omega)
    rw [dot,h 0 (by omega),ih e,Int.zero_mul,Int.zero_add]

theorem direction (a : Covers n rows) (l : 0<n) (e : det n (unit 0::r::rest) ≠ 0) :
    ∃ v : Vec, v 0=0 ∧ Perp n v rest ∧ (∃ z ∈ rows, dot n v z < 0) ∧
    ∀ z, dot n v z < 0 → det n (unit 0::z::rest) ≠ 0 := by
  let p := cross n (unit 0::rest)
  have f (z : Vec) : det n (unit 0::z::rest) = -dot n p z := by
    rw [switch,cofactor,dotSymm]
  have perp : Perp n p (unit 0::rest) := normal n _
  have zero : p 0=0 := (eval p l).symm.trans (perp _ (by simp))
  have y : ∃ i, i<n ∧ p i ≠ 0 := by
    apply Classical.byContradiction
    intro no
    have := vanishes (n:=n) (v:=p)
      (fun i u => Classical.byContradiction (fun t => no ⟨i,u,t⟩)) r
    rw [f,this] at e;omega
  obtain ⟨i,q,u⟩ := y
  by_cases h : p i<0
  · refine ⟨p,zero,fun z t => perp z (List.mem_cons_of_mem _ t),
      ⟨unit i,a i q,by rw [eval _ q];exact h⟩,?_⟩
    intro z w
    rw [f];omega
  refine ⟨scale (-1) p,by simp [scale,zero],?_,?_,?_⟩
  · intro z m
    rw [dotScale,perp z (List.mem_cons_of_mem _ m),Int.mul_zero]
  · exact ⟨unit i,a i q,by rw [dotScale,eval _ q];omega⟩
  intro z t
  rw [dotScale] at t
  rw [f];omega

theorem finish (a : Covers n rows) (l : 0<n) (h : Feasible n rows x) (p : 0<x 0)
    (t : active ⊆ rows) (g : Perp n x active)
    (e : det n (unit 0::(active++rest)) ≠ 0) :
    ∃ y rs, Feasible n rows y ∧ 0<y 0 ∧ rs ⊆ rows ∧ Perp n y rs ∧
      det n (unit 0::rs) ≠ 0 ∧ rs.length=active.length+rest.length := by
  induction rest generalizing x active with
  | nil => exact ⟨x,active,h,p,t,g,by simpa using e,by simp⟩
  | cons r rest ih =>
    have w := (front n r (unit 0::active) rest).mp e
    have z : det n (unit 0::r::(active++rest)) ≠ 0 := by
      rw [switch]
      exact Int.neg_ne_zero.mpr w
    obtain ⟨v,b,c,d,f⟩ := direction a l z
    obtain ⟨q,m,u,y,k,s⟩ := step h p b d
    have o : Perp n (next n x v q) (q::active) := by
      intro j t
      rcases List.mem_cons.mp t with rfl|t
      · exact s
      rw [atNext,g j t,c j (List.mem_append_left _ t)]
      simp
    obtain ⟨x',rs,F,P,T,G,E,L⟩ := ih y k (List.cons_subset.mpr ⟨m,t⟩) o (f q u)
    exact ⟨x',rs,F,P,T,G,E,by simp only [List.length_cons] at *;omega⟩

theorem vertex (a : Covers (d+1) rows) (h : Feasible (d+1) rows x) (p : 0<x 0) :
    ∃ y rs, Feasible (d+1) rows y ∧ 0<y 0 ∧ rs ⊆ rows ∧ Perp (d+1) y rs ∧
      det (d+1) (unit 0::rs) ≠ 0 ∧ rs.length=d := by
  have e := identity (d+1)
  rw [basis] at e
  simpa [basisLength] using finish (active:=[]) (rest:=(basis d).map shift)
    a (by omega) h p (by simp) (by simp [Perp]) (by simp only [List.nil_append,e];decide)

#print axioms direction
#print axioms vertex

end Pivot
end Exterior
