import InfluenceJunta
namespace Multilinear
namespace Influence
variable {i j n k d p q : Nat} {f g : Signal} {x s : Word}

theorem partialChange (f : Signal) (x y : Word) :
    change x.length f (x++y)=f (x++true::y)-f (x++false::y) := by
  induction x generalizing f with
  | nil => rfl
  | cons b x ih => exact ih (branch f b)

theorem bitLaw (r : i<n) : active n f i=true ↔
    ∃ x y : Word, x.length=i ∧ i+1+y.length=n ∧ f (x++true::y)≠f (x++false::y) := by
  rw [active,decide_eq_true_eq,alive]
  constructor
  · rintro ⟨w,m,g⟩
    have e : (w.take i).length=i := by rw [List.length_take];omega
    have h := partialChange f (w.take i) (w.drop i)
    rw [e,List.take_append_drop] at h
    refine ⟨_,_,e,show i+1+(w.drop i).length=n by rw [List.length_drop];omega,?_⟩
    rw [h] at g
    grind
  rintro ⟨x,y,m,l,g⟩
  refine ⟨x++y,by rw [List.length_append];omega,?_⟩
  rw [← m,partialChange]
  grind

theorem insertAt (x y : Word) : insert x.length (x++y)=x++true::y := by
  induction x with
  | nil => rfl
  | cons b x ih => simp only [List.length_cons,List.cons_append,insert,ih]

theorem coeffHit {y : Word} (l : (x++true::y).length=n)
    (g : coeff f (x++true::y)≠0) : active n f x.length=true := by
  rw [active,decide_eq_true_eq,alive]
  have m : (x++y).length=n-1 := by simp at l;rw [List.length_append];omega
  apply Classical.byContradiction
  intro v
  have a (t : Word) (p : t.length=(x++y).length) : change x.length f t=0 :=
    Classical.byContradiction fun u => v ⟨t,p.trans m,u⟩
  have b := agree (g:=fun _ => 0) (x++y) a
  rw [Cut.coeffLinear.1,project _ _ _ (by simp),insertAt] at b
  exact g b

#print axioms bitLaw
#print axioms coeffHit
end Influence
end Multilinear
