import CopyTopUp
namespace CutModel
namespace Transport
open Allocation
variable {vs : List Nat} {es : List Ticket} {s t : Volume}

theorem recover (k : Int) (a : vs.Nodup) (b : covers vs es)
    (h : floorAt k vs es s t) : repair k vs es s t := by
  induction es generalizing s t with
  | nil => exact baseRepair _ _ _ _ h
  | cons e es ih =>
    obtain ⟨i,j,n⟩ := e
    obtain ⟨l,r⟩ : i∈vs ∧ j∈vs := b ⟨i,j,n⟩ (by simp)
    have u : covers vs es := fun _ p => b _ (by simp [p])
    clear b
    induction n generalizing s t with
    | zero =>
      have e : floorAt k vs es s t := by
        intro x y
        have := h x y
        simp [slack,forced,part] at this ⊢
        exact this
      obtain ⟨d,f,p,q,m⟩ := ih u e
      exact ⟨d,f,p,q,0,by decide,by simp,by simpa [free] using m⟩
    | succ n step =>
      rcases allow k a l r h with v|v
      · obtain ⟨d,f,p,q,x,m,y,z⟩ := step v
        simp only [shift,undo] at z
        refine ⟨d,f,p,q,1+x,by omega,by simp at y ⊢;omega,?_⟩
        simpa only [show ((n+1 : Nat) : Int)-(1+x)=n-x by omega] using z
      obtain ⟨d,f,p,q,x,m,y,z⟩ := step v
      simp only [shift,undo] at z
      refine ⟨d,f,p,q,x,m,by simp at y ⊢;omega,?_⟩
      simpa only [show ((n+1 : Nat) : Int)-x=1+(n-x) by omega] using z

#print axioms recover
end Transport
end CutModel
