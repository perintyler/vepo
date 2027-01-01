import ScaleBound
namespace Counts
namespace Short
variable {α : Type} {x : α} {xs : List α} {ys : List Nat} {ps : System α}
  {p q : Rule α} {y d k : Nat}

theorem amount (f : Small (x::xs) k p) :
    (deficit xs ys p).toNat ≤ k*(1+ys.sum) := by
  have a : Small xs k p := ⟨f.1,fun _ m => f.2 _ (List.mem_cons_of_mem _ m)⟩
  have b := price (ys:=ys) a
  have := f.1
  unfold deficit
  rw [Nat.mul_add,Nat.mul_one]
  omega

theorem dims (f : Fits (x::xs) k ps) (l : 1 ≤ k) {b : Bid}
    (m : b ∈ trials x xs ys ps) : b.1 ≤ k ∧ b.2 ≤ k*(1+ys.sum) := by
  rcases List.mem_cons.mp m with rfl|r
  · exact ⟨l,Nat.zero_le _⟩
  rcases List.mem_append.mp r with t|t
  · obtain ⟨p,z,rfl⟩ := List.mem_map.mp t
    exact ⟨l,Nat.le_trans (Nat.div_le_self _ _) (amount (f p (List.mem_filter.mp z).1))⟩
  obtain ⟨p,z,rfl⟩ := List.mem_map.mp t
  have a := f p (List.mem_filter.mp z).1
  refine ⟨?_,amount a⟩
  have g := a.2 x (by simp)
  change (p.coeff x).toNat ≤ k
  omega

theorem scaledTotal (d : Nat) (ys : List Nat) : (scale d ys).sum = d*ys.sum := by
  induction ys with
  | nil => simp [scale]
  | cons y ys ih =>
    change d*y + (scale d ys).sum = _
    rw [ih,List.sum_cons,Nat.mul_add]

theorem stepSize (f : Fits (x::xs) k ps) (l : 1 ≤ k) {zs : List Nat}
    (e : recover xs x ps ys = some zs) : 1+zs.sum ≤ (2*k)*(1+ys.sum) := by
  obtain ⟨b,h,rfl⟩ := Option.map_eq_some_iff.mp e
  obtain ⟨m,n⟩ := dims f l (List.mem_of_find?_eq_some h)
  have := Nat.mul_le_mul_right ys.sum m
  rw [List.sum_cons,scaledTotal,Nat.mul_assoc,Nat.two_mul,Nat.mul_add,Nat.mul_one]
  rw [Nat.mul_add,Nat.mul_one] at n
  omega

def limit (k n : Nat) := (2*k)^(2^n-1)

theorem recur (k n : Nat) : limit k (n+1) = (2*k) * limit (2*k*k) n := by
  have p : 1 ≤ 2^n := Nat.pow_pos (by decide)
  have e : 2^(n+1)-1=1+2*(2^n-1) := by rw [Nat.pow_succ];omega
  have f : (2*k)^2 = 2*(2*k*k) := by grind
  unfold limit
  rw [e,Nat.pow_add,Nat.pow_one,Nat.pow_mul,f]

theorem compact (f : Fits xs k ps) (l : 1 ≤ k) (e : solve xs ps = some ys) :
    1+ys.sum ≤ limit k xs.length := by
  induction xs generalizing k ps ys with
  | nil =>
    have z := (sound e).2
    simp at z
    subst ys
    simp [limit]
  | cons x xs ih =>
    rw [solve,Option.bind_eq_some_iff] at e
    obtain ⟨zs,h,g⟩ := e
    have m := ih (projectedSize f l) (by exact Nat.mul_pos (by omega) l) h
    rw [List.length_cons,recur]
    exact Nat.le_trans (stepSize f l g) (Nat.mul_le_mul_left _ m)

#print axioms compact
end Short
end Counts
