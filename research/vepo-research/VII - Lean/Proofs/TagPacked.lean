import TagCount
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

def packed (T N U n : Int) :=
  ∃ e b c k : Int, N=e+T*(b+T*(c+T*k)) ∧ U=e+2*b-c ∧
    -6*n≤e ∧ e≤6*n ∧ -6*n≤b ∧ b≤6*n ∧ -6*n≤c ∧ c≤6*n

theorem packedAdd {T N U n M V m : Int} (h : packed T N U n) (y : packed T M V m) :
    packed T (N+M) (U+V) (n+m) := by
  obtain ⟨e,b,c,k,rfl,rfl,t⟩ := h
  obtain ⟨x,w,z,j,rfl,rfl,s⟩ := y
  exact ⟨e+x,b+w,c+z,k+j,by grind,by omega,by omega⟩

theorem packedSum {T : Int} (f g : X → Int) (xs : List X)
    (h : ∀ x, packed T (f x) (g x) 1) :
    packed T (xs.map f).sum (xs.map g).sum xs.length := by
  induction xs with
  | nil => exact ⟨0,0,0,0,by simp,by simp,by simp⟩
  | cons x xs ih =>
    rw [List.map_cons,List.map_cons,List.sum_cons,List.sum_cons,List.length_cons,
      Int.natCast_succ,Int.add_comm (xs.length : Int)]
    exact packedAdd (h x) ih

def group (T N U : Int) :=
  ∃ e b c k : Int, N=e+T*(b+T*(c+T*k)) ∧ U=e+2*b-c ∧
    0≤e ∧ e≤1 ∧ -2≤b ∧ b≤0 ∧ -3≤c ∧ c≤0

theorem combine {T N U M V P W : Int} (f : Int)
    (a : group T N U) (b : group T M V) (c : group T P W) :
    packed T (N+(T*T*T*f-1)*M+(T*T*T*f-1)*P) (U-V-W) 1 := by
  obtain ⟨e,x,y,k,t,rfl,u⟩ := a
  obtain ⟨g,j,l,m,s,rfl,v⟩ := b
  obtain ⟨h,o,p,n,r,rfl,w⟩ := c
  refine ⟨e-g-h,x-j-o,y-l-p,k-m-n+f*(M+P),?_,by omega,by omega⟩
  grind

#print axioms combine
end Tags
end EndTrim
