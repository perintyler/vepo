import WindowSharp
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

variable {zs : List Nat} {F : Nat → Nat → Prop}

theorem firstTotal (a : ∀ i∈xs, hits zs (fun x => A x ∧ F i x)=D) :
    layer zs A F xs 1=(xs.length : Int)*D := by
  induction xs with
  | nil => simp [layer,picks]
  | cons i xs ih =>
    rw [push,zeroLayer,a i List.mem_cons_self,ih (fun j y => a j (List.mem_cons_of_mem _ y)),
      List.length_cons,Int.natCast_succ,Int.add_mul,Int.one_mul]

noncomputable def amountAt (A : Nat → Prop) (K i : Nat) : Int := if A i then K else 0

theorem firstGaps (a : ∀ j∈xs, hits zs (fun x => F i x ∧ F j x)=amountAt A K (j-i)) :
    layer zs (F i) F xs 1=
      (((xs.map (·-i)).filter (fun d => decide (A d))).length : Int)*K := by
  induction xs with
  | nil => simp [layer,picks]
  | cons j xs ih =>
    rw [push,zeroLayer,a j List.mem_cons_self,ih (fun l y => a l (List.mem_cons_of_mem _ y)),
      List.map_cons,List.filter_cons,amountAt]
    by_cases u : A (j-i)
    · simp [u,Int.add_mul]
    simp [u]

#print axioms firstGaps
end Window
end Layers
end EndTrim
