import PeakLoad
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}
namespace Peak
variable {xs ys : Word}

theorem secondBound (r : Thin n R) (a : xs.Nodup) (p : ∀ i∈xs, i<n)
    (v : ys.Nodup) (l : ∀ x∈ys, x<n) :
    square R xs ys + xs.length ≤ weight R xs ys + xs.length*xs.length := by
  induction xs with
  | nil => simp [(empty R ys).2]
  | cons i xs ih =>
    obtain ⟨e,b⟩ := List.nodup_cons.mp a
    have q := fun j t => p j (List.mem_cons_of_mem _ t)
    have z := overlaps r (p i (by simp)) e q v l
    have := ih b q
    rw [addSquare,addWeight,List.length_cons]
    simp only [Nat.add_mul,Nat.mul_add,Nat.one_mul,Nat.mul_one]
    omega

theorem firstBound (g : Degree n d R) (p : ∀ i∈xs, i<n)
    (l : ∀ i∈xs, ∀ j<n, R i j → j∈ys) :
    xs.length*d≤weight R xs ys := by
  induction xs with
  | nil => simp
  | cons i xs ih =>
    have v := ih (fun _ t => p _ (List.mem_cons_of_mem _ t))
      (fun _ t => l _ (List.mem_cons_of_mem _ t))
    obtain ⟨zs,u,a,b⟩ := g i (p i (by simp))
    rw [addWeight,List.length_cons,Nat.succ_mul]
    apply Nat.add_le_add v
    apply Nat.le_trans a
    apply u.length_le_of_subset
    intro j z
    exact pickLaw.mpr ⟨l i (by simp) j (b j z).1 (b j z).2,(b j z).2⟩

theorem twice (x t : Nat) : 2*t*x≤x*x+t*t := by
  rcases Nat.le_total x t with h|h
  · obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le h
    simp only [Nat.mul_add,Nat.add_mul,Nat.mul_assoc,Nat.mul_comm d x]
    omega
  obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le h
  simp only [Nat.mul_add,Nat.add_mul,Nat.mul_assoc,Nat.mul_comm d t]
  omega

theorem moments (R : Graph) (xs ys : Word) (t : Nat) :
    2*t*weight R xs ys ≤ square R xs ys + ys.length*(t*t) := by
  induction ys with
  | nil => simp [weight,square]
  | cons y ys ih =>
    unfold weight square at *
    simp only [List.map_cons,List.sum_cons,List.length_cons,Nat.succ_mul ys.length,Nat.mul_add]
    have := twice (load R xs y) t
    omega

#print axioms moments
#print axioms secondBound
end Peak
end Incidence
end Rewire
end Envelope
