import RouteCaps
namespace Envelope
namespace Arms
variable {E : Extension} {v w : Word} {x c n m e d k : Nat}

theorem localCost (t : Separate tips (arms e) E) (nc : c ≠ 2)
    (a : Over E.fresh w) (f : Free (Path E (arms d)) w)
    (short : Short E w d c k) (inside : ∀ x, E.fresh x → Multi E x → x ∈ w)
    (sub : v ⊆ w) (p : Sum (Path E (arms d)) v c n)
    (r : Sum (Path E (arms e)) v 2 m) :
    n+v.length*e ≤ m+(forksIn E v).length*k := by
  classical
  induction v generalizing n m with
  | nil => simp [Sum] at p r;simp [p,r]
  | cons x v ih =>
    obtain ⟨i,j,h,b,rfl⟩ := p
    obtain ⟨u,z,g,y,rfl⟩ := r
    have tail := ih (fun _ t => sub (List.mem_cons_of_mem _ t)) b y
    have mem : x ∈ w := sub (by simp)
    rw [List.length_cons,Nat.succ_mul]
    by_cases gate : Multi E x
    · have := short x mem i h
      have := (price t g rfl).2 (a x mem)
      have eq : (forksIn E (x::v)).length = (forksIn E v).length+1 := by
        simp [forksIn,gate]
      rw [eq,Nat.succ_mul]
      omega
    have lim := solo t nc h g (by
      intro j fresh reach fork
      have ne : x ≠ j := fun eq => gate (eq.symm ▸ fork)
      exact f.2 j (inside j fresh fork) x mem ne reach)
    have eq : forksIn E (x::v) = forksIn E v := by simp [forksIn,gate]
    rw [eq]
    omega

theorem sharedCost (t : Separate tips (arms e) E) (nc : c ≠ 2)
    (a : Over E.fresh w) (short : Short E w d c k) (pos : 0 < k)
    (sub : v ⊆ w) (p : Sum (Path E (arms d)) v c n)
    (r : Sum (Path E (arms e)) v 2 m) :
    let g := (forksIn E v).length
    n+v.length*(e+1) ≤ m+v.length*k+g ∧
    (v.length*(e+2) ≤ m+g ∨ n+v.length*(e+1)+k ≤ m+v.length*k+g+1) := by
  classical
  induction v generalizing n m with
  | nil => simp [Sum] at p r; simp [p,r]
  | cons x v ih =>
    obtain ⟨i,j,h,b,rfl⟩ := p
    obtain ⟨u,z,g,y,rfl⟩ := r
    obtain ⟨one,two⟩ := ih (fun _ t => sub (List.mem_cons_of_mem _ t)) b y
    have mem : x ∈ w := sub (by simp)
    have len := short x mem i h
    have base := (price t g rfl).2 (a x mem)
    dsimp only
    rw [List.length_cons,Nat.succ_mul,Nat.succ_mul,Nat.succ_mul]
    by_cases gate : Multi E x
    · have eq : (forksIn E (x::v)).length = (forksIn E v).length+1 := by
        simp [forksIn,gate]
      rw [eq]
      omega
    have eq : forksIn E (x::v) = forksIn E v := by simp [forksIn,gate]
    rw [eq]
    have := unaryStep t nc h g gate
    omega

theorem sharedLimit (t : Separate tips (arms e) E) (nc : c ≠ 2)
    (a : Over E.fresh w) (short : Short E w d c k) (pos : 0 < k)
    (len : 2 ≤ w.length) (cap : n ≤ w.length + (w.length-1)*k)
    (p : Sum (Path E (arms d)) w c n) (r : Sum (Path E (arms e)) w 2 m) :
    n+w.length*e+w.length ≤ m+(w.length-1)*k+(forksIn E w).length+1 := by
  have z := (sharedCost t nc a short pos (fun _ h => h) p r).2
  have eq : (w.length-1)*k+k=w.length*k := by
    rw [← Nat.succ_mul,show (w.length-1).succ=w.length by omega]
  rw [Nat.mul_succ,Nat.mul_succ] at z
  omega

#print axioms localCost
#print axioms sharedLimit
end Arms
end Envelope
