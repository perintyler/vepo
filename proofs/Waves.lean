import Margin
namespace Waves

def capacity (r early late : Nat) := (2^early-1)*2^r + (2^late-1)

/-- On the no-positive branch each block uses e early and l late slots.
    Nonzero early words can reuse all r late slots for identification. -/
inductive Allocation (r : Nat) : List Nat → Nat → Nat → Nat → Prop
  | skip {xs} : Allocation r xs 0 0 0
  | take {a xs e l t i j k} : k ≤ a → k ≤ capacity r i j →
      Allocation r xs e l t → Allocation r (a::xs) (i+e) (j+l) (k+t)

def Possible (xs : List Nat) (s : Nat) :=
  ∃ e r, e+r=xs.length ∧ Allocation r xs e r s

variable {r e l s a y z : Nat} {xs mid rest : List Nat}

theorem early (front : List Nat) (plan : Allocation r xs e l s) :
    Allocation r (front ++ xs) (front.length+e) l (clip (2^r) front+s) := by
  induction front with
  | nil => simpa [clip] using plan
  | cons x f ih =>
    have t := Allocation.take (a:=x) (i:=1) (j:=0) (k:=min (2^r) x)
      (Nat.min_le_right _ _) (by simp [capacity]; exact Nat.min_le_left _ _) ih
    simpa [clip,Nat.add_assoc,Nat.add_comm,Nat.add_left_comm] using t

theorem fullEarly (front : List Nat) (plan : Allocation r xs e l s)
    (fits : ∀ x ∈ front, x ≤ 2^r) :
    Allocation r (front ++ xs) (front.length+e) l (front.sum+s) := by
  have eq : front.map (min (2^r)) = front := by
    rw [← List.map_id (l:=front)] at *
    simp only [List.map_map,Function.comp_def,id_eq]
    exact List.map_inj_left.mpr (fun x m => Nat.min_eq_right (fits x (by simpa)))
  simpa [clip,eq] using early front plan

def large (a : Nat) (mid : List Nat) (y z : Nat) (rest : List Nat) :=
  a :: (mid ++ y :: z :: rest)

theorem schedules (gt : 2*2^rest.length < a) (le : a ≤ 4*2^rest.length)
    (hy : y ≤ 2*2^rest.length) (g : geom (z::rest)) (ord : sorted (large a mid y z rest)) :
    ∃ s, Possible (large a mid y z rest) s ∧
      5*((large a mid y z rest).sum+1) ≤ 7*s := by
  let d := rest.length
  let h := 2^d
  let m := mid.sum+y
  let u := clip (2*h) mid + y
  let v := clip h mid + min h y
  let S₁ := a+m
  let S₂ := 2*h+u+z
  let S₃ := min a (3*h)+v+min z (h-1)
  let S₄ := a+mid.sum+min y (2*h-1)+min z 1
  let L := large a mid y z rest
  have hp : 0 < h := Nat.pow_pos (by decide)
  have c : 2^(d+1) = 2*h := by rw [Nat.pow_succ,Nat.mul_comm]
  have c' : 2^(d+2) = 4*h := by rw [Nat.pow_succ,c]; omega
  have zg : z ≤ h := g.1
  change 2*h < a at gt
  change a ≤ 4*h at le
  change y ≤ 2*h at hy
  have fits : ∀ x ∈ a::mid, x ≤ 2^(d+2) := by
    intro x b
    rw [c']
    rcases List.mem_cons.mp b with rfl|m'
    · exact le
    exact Nat.le_trans ((List.pairwise_cons.mp ord).1 x (by simp [m'])) le
  have len : L.length = mid.length+d+3 := by simp [L,large,d]; omega
  have p₁ : Possible L S₁ := by
    have p := Allocation.take (i:=0) (j:=d+2) (a:=y) (k:=y) (Nat.le_refl _)
      (by simp [capacity,c']; omega) (Allocation.skip (r:=d+2) (xs:=z::rest))
    have t := fullEarly (a::mid) p fits
    refine ⟨mid.length+1,d+2,by omega,?_⟩
    simpa [L,large,S₁,m,Nat.add_assoc] using t
  have p₄ : Possible L S₄ := by
    have p := Allocation.take (i:=0) (j:=1) (a:=z) (k:=min z 1) (Nat.min_le_left _ _)
      (by simp [capacity]; exact Nat.min_le_right _ _) (Allocation.skip (r:=d+2) (xs:=rest))
    have q := Allocation.take (i:=0) (j:=d+1) (a:=y) (k:=min y (2*h-1))
      (Nat.min_le_left _ _) (by simp [capacity,c]; exact Nat.min_le_right _ _) p
    have t := fullEarly (a::mid) q fits
    refine ⟨mid.length+1,d+2,by omega,?_⟩
    simpa [L,large,S₄,Nat.add_assoc] using t
  have p₂ : Possible L S₂ := by
    have p := Allocation.take (i:=0) (j:=d+1) (a:=z) (k:=z) (Nat.le_refl _)
      (by simp [capacity,c]; omega) (Allocation.skip (r:=d+1) (xs:=rest))
    have t := early (a::(mid++[y])) p
    refine ⟨mid.length+2,d+1,by omega,?_⟩
    simpa [L,large,S₂,u,clip,c,Nat.min_eq_left (Nat.le_of_lt gt),
      Nat.min_eq_right hy,Nat.add_assoc] using t
  have p₃ : Possible L S₃ := by
    have p := Allocation.take (i:=0) (j:=d) (a:=z) (k:=min z (h-1))
      (Nat.min_le_left _ _) (by simp [capacity,h]; exact Nat.min_le_right _ _) (Allocation.skip (r:=d) (xs:=rest))
    have t := Allocation.take (i:=2) (j:=0) (a:=a) (k:=min a (3*h))
      (Nat.min_le_left _ _) (by simp [capacity,h]; exact Nat.min_le_right _ _) (early (mid++[y]) p)
    refine ⟨mid.length+3,d,by omega,?_⟩
    simpa [L,large,S₃,v,clip,h,Nat.add_assoc,Nat.add_comm,Nat.add_left_comm] using t
  have ord' := (List.pairwise_append.mp (List.pairwise_cons.mp ord).2).2.1
  have zy : z ≤ y := (List.pairwise_cons.mp ord').1 z (by simp)
  have big : u=m ∨ 2*h+y < m := by
    have := clipBound (2*h) mid
    unfold u m; omega
  have small : v=m ∨ h ≤ v := by
    have := clipBound h mid
    unfold v m; omega
  let S := max (max S₁ S₂) (max S₃ S₄)
  have both (j k : Nat) (a' : Possible L j) (b' : Possible L k) : Possible L (max j k) := by
    rcases Nat.le_total j k with t|t
    · rwa [Nat.max_eq_right t]
    · rwa [Nat.max_eq_left t]
  refine ⟨S,both _ _ (both _ _ p₁ p₂) (both _ _ p₃ p₄),?_⟩
  have a₁ : S₁ ≤ S := by unfold S; omega
  have a₂ : S₂ ≤ S := by unfold S; omega
  have a₃ : S₃ ≤ S := by unfold S; omega
  have a₄ : S₄ ≤ S := by unfold S; omega
  unfold S₁ at a₁
  unfold S₂ at a₂
  unfold S₃ at a₃
  unfold S₄ at a₄
  have ym : y ≤ m := by unfold m; omega
  have ans := margin (x:=a-2*h) (s:=S) hp (by omega) ym hy zy zg (tailBound rest g.2)
    (tailRefine g.2 (List.pairwise_cons.mp ord').2) big small
    (by omega) a₂ (by omega) (by unfold m; omega)
  simp only [large,List.sum_cons,List.sum_append]
  unfold m at ans
  omega

#print axioms schedules
end Waves
