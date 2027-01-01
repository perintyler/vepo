import GameRules
namespace Occupancy
namespace Game
open Batch Counts
variable {I J : Type} {rows : List I} {cols : List J} {M : I → J → Int} {ys : List Nat}

theorem positive (p : Solves cols ys (rules rows M)) : mixed rows cols M := by
  have h := p base List.mem_cons_self
  simp only [Holds,read,base,constant,Int.mul_one] at h
  refine ⟨_,subset cols ys,by omega,?_⟩
  intro i m
  have b := p (row M i) (List.mem_cons_of_mem _ (List.mem_map_of_mem m))
  simpa only [Holds,read,row,Int.natCast_zero] using b

theorem negative (p : Solves (rules rows M) ys (Dual.dual cols)) :
    prior rows cols M := by
  obtain ⟨h,q⟩ := Dual.shape.mp p
  cases ys with
  | nil => simp [rules,dot] at h
  | cons k ks =>
    simp only [rules,dot,pull,Dual.rhs,base,row,Int.natCast_one,Int.natCast_zero,
      constant,Int.mul_zero,Int.one_mul,Int.add_zero] at h
    refine ⟨_,subset rows ks,?_⟩
    intro j m
    have a := q j m
    simp only [rules,dot,pull,Dual.column,base,row] at a
    have e (l : List I) : add l (fun i => -M i j)= -add l (fun i => M i j) := by
      induction l <;> simp_all only [add] <;> omega
    rw [e] at a
    omega

theorem exclusive (p : mixed rows cols M) (q : prior rows cols M) : False := by
  obtain ⟨xs,b,t,u⟩ := p
  obtain ⟨is,d,v⟩ := q
  have a := Marginal.weaker (xs:=is) (f:=fun _ => 0)
    (g:=fun i => add xs (M i)) (fun i m => u _ (d m))
  have c := Marginal.weaker (xs:=xs) (f:=fun j => add is (fun i => M i j))
    (g:=fun _ => -1) (fun j m => by have := v _ (b m);omega)
  rw [constant,exchange] at a
  rw [constant] at c
  omega

#print axioms negative
#print axioms exclusive
end Game
end Occupancy
