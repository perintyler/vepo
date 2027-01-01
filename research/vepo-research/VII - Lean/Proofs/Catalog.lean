import OneForecast
namespace Occupancy
namespace Check
variable {k n T b : Nat} {f g : Row}

def counts : Nat → Row → List Int
  | 0,_ => []
  | k+1,f => f (k+1)::counts k f

theorem eq (h : counts k f=counts k g) : Same k f g := by
  induction k with
  | zero => intro _ l u; omega
  | succ k ih =>
    simp only [counts,List.cons.injEq] at h
    intro i p q
    by_cases e : i=k+1
    · exact e ▸ h.1
    exact ih h.2 i p (by omega)

def catalog (T b : Nat) : Nat → Nat → List (Int × List Int)
  | 0,n => if n=0 then [(0,[])] else []
  | k+1,n =>
    (List.range (n/(k+1)+1)).flatMap fun a =>
      (catalog T b k (n-(k+1)*a)).map fun r =>
        (r.1+(a:Int)*((T:Int)^b-((T:Int)-↑(k+1:Nat))^b),(a:Int)::r.2)

theorem nonneg (h : ∀ i≤k, 0≤f i) : 0≤mass k f := by
  have e : sum (k+1) (fun _ => 0)=0 := by simpa using times (k+1) 0 f
  apply Int.le_trans (Int.le_of_eq e.symm)
  exact mono fun i l => Int.mul_nonneg (Int.natCast_nonneg _) (h i (by omega))

theorem included (h : Valid k n f) (T b : Nat) :
    (forecast k T f b,counts k f) ∈ catalog T b k n := by
  induction k generalizing n with
  | zero =>
    have z := h.2
    simp [mass,sum] at z
    simp [catalog,forecast,counts,sum,show n=0 by omega]
  | succ k ih =>
    have l : ∀ i≤k, 0≤f i := fun i p => h.1 i (by omega)
    have z := nonneg l
    let a := (f (k+1)).toNat
    have e : (a:Int)=f (k+1) := Int.toNat_of_nonneg (h.1 _ (Nat.le_refl _))
    have t : mass k f+↑((k+1)*a)=(n:Int) := by
      rw [Int.natCast_mul,e]
      exact h.2
    have u : (k+1)*a≤n := by omega
    have p : a≤n/(k+1) := (Nat.le_div_iff_mul_le (by omega)).mpr (by rwa [Nat.mul_comm])
    have q : Valid k (n-(k+1)*a:Nat) f := ⟨l,by omega⟩
    apply List.mem_flatMap.mpr
    refine ⟨a,List.mem_range.mpr (by omega),List.mem_map.mpr ⟨_,ih q,?_⟩⟩
    dsimp only
    rw [e]
    rfl

def Separates (T b : Nat) :=
  ∀ f g, Valid T T f → Valid T T g → forecast T T f b=forecast T T g b → Same T f g

def check (T b : Nat) :=
  let xs := catalog T b T T
  xs.all fun x => xs.all fun y => (x.1 != y.1 || x.2 == y.2)

theorem sound (p : check T b) : Separates T b := by
  intro f g a c d
  have t := List.all_eq_true.mp (List.all_eq_true.mp p _ (included a T b)) _ (included c T b)
  apply eq
  simpa [d] using t

#print axioms sound
end Check
end Occupancy
