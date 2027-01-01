import CopyCuts
namespace CutModel
namespace Transport
open Allocation
variable {vs : List Nat} {es : List Ticket} {s t : Volume}

theorem undo (s : Volume) (i : Nat) (x y : Int) :
    debit (debit s i x) i y=debit s i (x+y) := by
  funext k
  unfold debit
  split <;> omega

theorem free (s : Volume) (i : Nat) : debit s i 0=s := by funext k;simp [debit]

theorem restore (a : vs.Nodup) (b : covers vs es) (c : outside vs s t)
    (h : hall vs es s t) : split es s t := by
  induction es generalizing s t with
  | nil =>
    intro i
    by_cases e : i∈vs
    · have x := h (fun k => decide (k=i)) (fun _ => false)
      have y := h (fun _ => false) (fun k => decide (k=i))
      simp only [slack,forced,unit _ _ _ a e,blank] at x y
      omega
    exact c i e
  | cons e es ih =>
    obtain ⟨i,j,n⟩ := e
    obtain ⟨l,r⟩ : i∈vs ∧ j∈vs := b ⟨i,j,n⟩ (by simp)
    have u : covers vs es := fun _ p => b _ (by simp [p])
    clear b
    induction n generalizing s t with
    | zero =>
      have d : hall vs es s t := by
        intro x y
        have := h x y
        simp [slack,forced,part] at this ⊢
        exact this
      refine ⟨0,by decide,by simp,?_⟩
      simpa [free] using ih u c d
    | succ n step =>
      rcases choose a l r h with v|v
      · have o : outside vs (debit s i 1) t := by
          intro k p
          have f : k≠i := by rintro rfl;exact p l
          simpa [debit,f] using c k p
        obtain ⟨x,m,y,z⟩ := step o v
        simp only [undo] at z
        refine ⟨1+x,by omega,by simp at y ⊢;omega,?_⟩
        simpa only [show ((n+1 : Nat) : Int)-(1+x)=n-x by omega] using z
      have o : outside vs s (debit t j 1) := by
        intro k p
        have f : k≠j := by rintro rfl;exact p r
        simpa [debit,f] using c k p
      obtain ⟨x,m,y,z⟩ := step o v
      simp only [undo] at z
      refine ⟨x,m,by simp at y ⊢;omega,?_⟩
      simpa only [show ((n+1 : Nat) : Int)-x=1+(n-x) by omega] using z

#print axioms restore
end Transport
end CutModel
