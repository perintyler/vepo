import InfluenceCenter
namespace Multilinear
namespace Influence
variable {i j n k d p q : Nat} {f g : Signal} {x s : Word}

def edges (n : Nat) (f : Signal) : Nat → Nat
  | 0 => 0
  | i+1 => edges n f i+mass (n-1) (change i f)

theorem edgeStep (n k : Nat) (f : Signal) (a : k≤n) :
    edges (n+1) f (k+1)=mass n (delta f)+edges n (branch f false) k+edges n (branch f true) k := by
  induction k with
  | zero => simp [edges,change]
  | succ k ih =>
    have v := ih (by omega)
    cases n with
    | zero => omega
    | succ n =>
      rw [edges,v,edges.eq_2 _ (branch f false),edges.eq_2 _ (branch f true)]
      have e : mass (n+1) (change (k+1) f)=
          mass n (change k (branch f false))+mass n (change k (branch f true)) := rfl
      simp only [Nat.add_sub_cancel,e]
      omega

theorem identityEdges (h : binary n f) :
    effort n (center f)=4*(edges n f n : Rat) := by
  induction n generalizing f with
  | zero => simp [effort,edges,Rat.mul_zero]
  | succ n ih =>
    have l := ih (side h false)
    have r := ih (side h true)
    change energy n (delta (center f))+effort n (center (branch f false))+
      effort n (center (branch f true))=_
    rw [l,r,countEdges h,edgeStep n n _ (Nat.le_refl _),Rat.natCast_add,
      Rat.natCast_add,Rat.mul_add,Rat.mul_add]

theorem totalEdges (a : degreeLE n d f) (h : binary n f) : 2*edges n f n≤d*2^n := by
  have e := estimate (centered a)
  rw [identityEdges h,norm h] at e
  apply Rat.natCast_le_natCast.mp
  rw [Rat.natCast_mul,Rat.natCast_mul d]
  grind

#print axioms totalEdges
end Influence
end Multilinear
