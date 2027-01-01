import IncidenceExpansion
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}

theorem beginCount (g : Degree n d R) (a : 2≤d) : (lost n (start n R)).length=0 := by
  apply List.length_eq_zero_iff.mpr
  rw [List.eq_nil_iff_forall_not_mem]
  intro i m
  obtain ⟨p,q⟩ := mem.mp m
  obtain ⟨ys,u,l,v⟩ := g i p
  have t : 2≤ys.length := by omega
  match ys with
  | [] => simp at t
  | [_] => simp at t
  | j::k::ys =>
    obtain ⟨b,w⟩ := v j (by simp)
    obtain ⟨c,z⟩ := v k (by simp)
    have ne : j≠k := fun e => (List.nodup_cons.mp u).1 (by simp [e])
    exact q ⟨cutoff n+i,.inr (.inl ⟨i,p,i,p,rfl,rfl,rfl⟩),j,b,k,c,ne,
      .inr (.inr ⟨i,p,j,b,rfl,rfl,w⟩),.inr (.inr ⟨i,p,k,c,rfl,rfl,z⟩)⟩

theorem endCount (n : Nat) (R : Graph) : (lost n (finish n R)).length=n := by
  have h : lost n (finish n R)=List.range n := by
    unfold lost
    apply List.filter_eq_self.mpr
    intro i _
    simp only [decide_eq_true_eq]
    rintro ⟨x,_,j,p,k,q,z,e,f⟩
    obtain ⟨a,_,t,u⟩ := incoming (Nat.le_refl _) p e
    obtain ⟨b,_,r,w⟩ := incoming (Nat.le_refl _) q f
    simp at u w
    omega
  rw [h,List.length_range]

variable {P : Graph → Prop}

theorem barrier (r : Thin n R) (g : Degree n d R) (a : 2≤d) (b : d≤n)
    (w : Track (vis n) (base n+k) P (start n R) (finish n R)) :
    d*(d-1) ≤ 2*k := by
  obtain ⟨G,l,h,t⟩ := point (k:=d) r rfl w (by rw [beginCount g a];omega)
    (by rw [endCount];exact b)
  have e := expansion r g (nodup n G) (fun _ m => (mem.mp m).1)
  have z := capacity r h l
  rw [t] at e z
  unfold base cutoff at z
  rw [Nat.mul_sub,Nat.mul_one]
  rw [Nat.mul_add,Nat.mul_one,Nat.mul_left_comm] at e
  omega

theorem lower (r : Thin n R) (g : Degree n d R) (a : 2≤d) (b : d≤n)
    (w : Toggles (vis n) (base n+k) P (start n R) (finish n R)) :
    d*(d-1) ≤ 2*k := barrier r g a b (rowsOfEdges w)

#print axioms lower
#print axioms barrier
end Incidence
end Rewire
end Envelope
