import PeakBridge
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}
namespace Peak
variable {xs ys : Word}

noncomputable def load (R : Graph) (xs : Word) (j : Nat) :=
  (pick xs (fun i => R i j)).length

noncomputable def weight (R : Graph) (xs ys : Word) :=
  (ys.map (load R xs)).sum

noncomputable def square (R : Graph) (xs ys : Word) :=
  (ys.map (fun j => load R xs j * load R xs j)).sum

theorem hit (p : R i j) : load R (i::xs) j=load R xs j+1 := by
  simp [load,pick,p]

theorem miss (p : ¬R i j) : load R (i::xs) j=load R xs j := by
  simp [load,pick,p]

theorem addWeight (R : Graph) (i : Nat) (xs ys : Word) :
    weight R (i::xs) ys=weight R xs ys+(pick ys (R i)).length := by
  induction ys with
  | nil => simp [weight,pick]
  | cons y ys ih =>
    unfold weight pick at *
    by_cases h : R i y
    · simp [h,hit h,ih];omega
    simp [h,miss h,ih,Nat.add_assoc]

theorem addSquare (R : Graph) (i : Nat) (xs ys : Word) :
    square R (i::xs) ys=square R xs ys+2*weight R xs (pick ys (R i))+(pick ys (R i)).length := by
  induction ys with
  | nil => simp [square,weight,pick]
  | cons y ys ih =>
    unfold square weight pick at *
    by_cases h : R i y
    · simp [h,hit h,ih,Nat.add_mul,Nat.mul_add];omega
    simp [h,miss h,ih];omega

theorem sparse (r : Thin n R) (a : i<n) (b : j<n) (e : i≠j)
    (v : ys.Nodup) (l : ∀ x∈ys, x<n) :
    (pick (pick ys (R i)) (R j)).length≤1 := by
  apply count (ys:=[0]) (R:=fun _ _ => True) (distinct (distinct v _) _)
  · exact fun _ _ => ⟨0,by simp,trivial⟩
  intro x p y q _ _ _
  obtain ⟨s,t⟩ := pickLaw.mp p
  obtain ⟨g,h⟩ := pickLaw.mp q
  obtain ⟨f,u⟩ := pickLaw.mp s
  obtain ⟨k,w⟩ := pickLaw.mp g
  exact r i a j b e x (l x f) y (l y k) u w t h

theorem empty (R : Graph) (ys : Word) : weight R [] ys=0 ∧ square R [] ys=0 := by
  induction ys with
  | nil => simp [weight,square]
  | cons y ys ih =>
    unfold square weight at *
    simp [show load R [] y=0 by simp [load,pick],ih]

theorem overlaps (r : Thin n R) (a : i<n) (e : i∉xs) (p : ∀ j∈xs, j<n)
    (v : ys.Nodup) (l : ∀ x∈ys, x<n) :
    weight R xs (pick ys (R i))≤xs.length := by
  induction xs with
  | nil => rw [(empty ..).1];exact Nat.zero_le _
  | cons j xs ih =>
    rw [addWeight,List.length_cons]
    simp only [List.mem_cons,not_or] at e
    obtain ⟨g,t⟩ := e
    exact Nat.add_le_add (ih t (fun _ u => p _ (List.mem_cons_of_mem _ u)))
      (sparse r a (p j (by simp)) g v l)

#print axioms overlaps
end Peak
end Incidence
end Rewire
end Envelope
