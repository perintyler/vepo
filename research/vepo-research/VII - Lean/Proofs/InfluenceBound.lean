import InfluenceEnergy
namespace Multilinear
namespace Influence
variable {i j n k d p q : Nat} {f g : Signal} {x s : Word}

theorem arithmetic {a b c e u v w z : Rat} (d : Nat)
    (h : a+b=2*c+2*e) (g : u+v=2*w+2*z)
    (r : u≤2*((d+1 : Nat):Rat)*a) (p : v≤2*(d:Rat)*b) :
    b+z+w≤2*((d+1 : Nat):Rat)*(e+c) := by
  have t := congrArg (fun x => (d:Rat)*x) h
  grind

theorem base {a b c d e : Rat} (u : a≤2*((0 : Nat):Rat)*e) (p : b=0)
    (g : a+b=2*c+2*d) : d+c≤0 := by grind

theorem positive (x : Rat) : 0≤x*x := by
  rcases @Rat.le_total 0 x with h|h
  · exact Rat.mul_nonneg h h
  have p : 0≤ -x := by grind
  rw [show x*x=(-x)*(-x) by grind]
  exact Rat.mul_nonneg p p

theorem baseSquare (x : Rat) (d : Nat) : 0≤2*(d : Rat)*(x*x) := by
  have h : 0≤(d : Rat) := Rat.natCast_le_natCast.mpr (Nat.zero_le d)
  exact Rat.mul_nonneg (by grind) (positive _)

theorem estimate (a : degreeLE n d f) : effort n f≤2*(d : Rat)*energy n f := by
  induction n generalizing f d with
  | zero => exact baseSquare _ d
  | succ n ih =>
    let s : Signal := fun x => branch f true x+branch f false x
    have e : degreeLE n d s := by
      rw [show s=(fun x => branch f false x+branch f true x) by funext x;exact Rat.add_comm _ _]
      exact total a
    have r := ih e
    have g := effortLaw n (branch f true) (branch f false)
    have h := squareLaw n (branch f true) (branch f false)
    change effort n s+effort n (delta f)=_ at g
    change energy n s+energy n (delta f)=_ at h
    rw [effort,energy]
    cases d with
    | zero =>
      obtain ⟨u,v⟩ := zero (nothing a)
      simpa [u,Rat.zero_mul,Rat.zero_add,Rat.mul_zero] using base r v g
    | succ d =>
      have w : effort n (delta f)≤2*(d : Rat)*energy n (delta f) :=
        ih (reduce (i:=0) a (Nat.zero_le _))
      exact arithmetic d h g r w

#print axioms estimate
end Influence
end Multilinear
