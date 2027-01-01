import Weight
namespace PairBound
open Classical
variable {X I : Type}

theorem average {xs : List X} {A B : X → Prop} {q}
    (dis : ∀ x∈xs, A x → ¬ B x)
    (pos : 0<number xs A) (size : number xs A+number xs B≤q) :
    total xs (fun x => if ¬ B x then wt q (number (xs.erase x) A) (number (xs.erase x) B)
                        else 0) =
      xs.length*wt q (number xs A) (number xs B) := by
  let a := number xs A
  let b := number xs B
  let w := wt q a b
  let v := wt q (a-1) b
  let f (x : X) := if ¬ B x then wt q (number (xs.erase x) A) (number (xs.erase x) B) else 0
  have step : a*v=(a+b)*w := by
    have e : a-1+1=a := by unfold a; omega
    have r := first (q:=q) (a:=a-1) (b:=b) (by rw [e]; exact size)
    rw [e] at r
    exact r
  have eq : total xs (fun x => f x+((if A x then w else 0)+(if B x then w else 0))) =
      total xs (fun x => w+(if A x then v else 0)) := by
    apply same
    intro x hx
    have ha := debit hx A
    have hb := debit hx B
    by_cases l : B x
    · have z : ¬ A x := fun m => dis x hx m l
      simp [f,l,z]
    · have z : number (xs.erase x) B=b := by unfold b; simp [l] at hb; exact hb
      by_cases m : A x
      · have r : number (xs.erase x) A=a-1 := by unfold a; simp [m] at ha; omega
        simp [f,z,l,m,r,v,Nat.add_comm]
      · have r : number (xs.erase x) A=a := by unfold a; simp [m] at ha; exact ha
        simp [f,z,l,m,r,w]
  rw [plus,plus,plus,indicate,indicate,indicate,const,← Nat.add_mul] at eq
  change total xs f+(a+b)*w=xs.length*w+a*v at eq
  rw [step] at eq
  exact Nat.add_right_cancel eq

def Cross (xs : List X) (is : List I) (A B : I → X → Prop) :=
  ∀ i∈is, ∀ j∈is, i≠j → ∃ x∈xs, A i x ∧ B j x

theorem elimFirst {xs : List X} {is : List I} {A B : I → X → Prop} {x : X}
    (d : xs.Nodup) (p : Cross xs is A B) :
    Cross (xs.erase x) (is.filter fun j => decide (¬ B j x)) A B := by
  intro i hi j hj ne
  simp only [List.mem_filter,decide_eq_true_eq] at hi hj
  obtain ⟨y,m,k,r⟩ := p i hi.1 j hj.1 ne
  have diff : y≠x := by rintro rfl; exact hj.2 r
  exact ⟨y,d.mem_erase_iff.mpr ⟨diff,m⟩,k,r⟩

theorem countPos {xs : List X} {p : X → Prop} {x} (m : x∈xs) (a : p x) :
    0<number xs p := by have := debit m p; simp [a] at this; omega

theorem many {is : List I} (u : is.Nodup) (m : 1<is.length) (i : I) (h : i∈is) :
    ∃ j∈is, i≠j := by
  have e := List.length_erase_of_mem h
  obtain ⟨j,d⟩ := List.exists_mem_of_ne_nil _ (show is.erase i≠[] by intro z; rw [z] at e; simp at e; omega)
  exact ⟨j,(u.mem_erase_iff.mp d).2,Ne.symm (u.mem_erase_iff.mp d).1⟩

theorem keep (is : List I) (P : I → Prop) (f : I → Nat) :
    total is (fun i => if ¬ P i then f i else 0) =
    total (is.filter fun i => decide (¬ P i)) f := by
  induction is with
  | nil => rfl
  | cons i is ih => simp at ih; by_cases b : P i <;> simp [b,addFirst,ih]

theorem pairs {xs : List X} {is : List I} {A B : I → X → Prop} {q}
    (d : xs.Nodup) (u : is.Nodup) (p : Cross xs is A B)
    (dis : ∀ i∈is, ∀ x∈xs, A i x → ¬B i x)
    (bound : ∀ i∈is, number xs (A i)+number xs (B i)≤q) :
    total is (fun i => wt q (number xs (A i)) (number xs (B i))) ≤ fact q := by
  generalize hv : xs.length = n
  induction n using Nat.strongRecOn generalizing xs is with
  | ind n ih =>
    by_cases small : is.length≤1
    · have z := monotone (xs:=is) (g:=fun _ => fact q) (f:=fun i =>
        wt q (number xs (A i)) (number xs (B i))) (by
          intro i _
          exact Nat.div_le_self _ _)
      rw [const] at z
      exact Nat.le_trans z (by simpa using Nat.mul_le_mul_right (fact q) small)
    have hits : ∀ i∈is, 0<number xs (A i) := by
      intro i hi
      obtain ⟨j,hj,ne⟩ := many u (by omega) i hi
      obtain ⟨x,hx,r,_⟩ := p i hi j hj ne
      exact countPos hx r
    have pos : 0<xs.length := by
      obtain ⟨i,h⟩ := List.exists_mem_of_ne_nil _ (show is≠[] by intro z; simp [z] at small)
      exact Nat.lt_of_lt_of_le (hits i h) (List.length_filter_le _ _)
    let f (x : X) (i : I) := if ¬B i x then
      wt q (number (xs.erase x) (A i)) (number (xs.erase x) (B i)) else 0
    have localBound : ∀ x∈xs, total is (f x)≤fact q := by
      intro x hx
      unfold f
      rw [keep is (fun i => B i x) (fun i => wt q (number (xs.erase x) (A i)) (number (xs.erase x) (B i)))]
      apply ih (xs.erase x).length (by rw [List.length_erase_of_mem hx]; omega)
        (d.erase x) (u.filter _) (elimFirst d p)
      · intro i hi y hy
        exact dis i (List.mem_filter.mp hi).1 y (List.mem_of_mem_erase hy)
      · intro i hi
        have := bound i (List.mem_filter.mp hi).1
        have z := debit hx (A i)
        have r := debit hx (B i)
        omega
      · rfl
    have z := monotone (g:=fun _ => fact q) localBound
    rw [const,swap] at z
    apply Nat.le_of_mul_le_mul_right _ pos
    rw [linear,Nat.mul_comm (fact q)]
    apply Nat.le_trans _ z
    apply monotone
    intro i hi
    rw [Nat.mul_comm]
    exact Nat.le_of_eq (average (dis i hi) (hits i hi) (bound i hi)).symm

theorem bollobas {xs : List X} {is : List I} {A B : I → X → Prop} {q}
    (d : xs.Nodup) (u : is.Nodup) (p : Cross xs is A B)
    (dis : ∀ i∈is, ∀ x∈xs, A i x → ¬B i x)
    (bound : ∀ i∈is, number xs (A i)+number xs (B i)=q) :
    is.length ≤ mid q := by
  have z := pairs d u p dis (fun i hi => Nat.le_of_eq (bound i hi))
  apply Nat.le_of_mul_le_mul_right _ (factPos q)
  rw [Nat.mul_comm (mid q),← const is]
  apply Nat.le_trans _ (Nat.mul_le_mul_right (mid q) z)
  rw [linear]
  apply monotone
  intro i hi
  have h := bound i hi
  have f := normalize (Nat.le_of_eq h)
  rw [← f]
  exact Nat.mul_le_mul_left _ (by rw [h]; exact peak h)

#print axioms pairs
#print axioms bollobas
end PairBound
