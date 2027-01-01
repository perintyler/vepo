import WindowSingle
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

variable {zs : List Nat} {F : Nat → Nat → Prop}

def pairsCorrect (zs : List Nat) (F : Nat → Nat → Prop) (A : Nat → Prop) (K : Nat)
    (xs : List Nat) :=
  xs.Pairwise fun i j => hits zs (fun x => F i x ∧ F j x)=amountAt A K (j-i)

theorem secondTotal (h : pairsCorrect zs F A K xs) :
    layer zs anyCell F xs 2=(points A xs : Int)*K := by
  induction xs with
  | nil => simp [layer,picks,points,gaps]
  | cons i xs ih =>
    obtain ⟨a,b⟩ := List.pairwise_cons.mp h
    have t : (fun x => anyCell x ∧ F i x)=F i := by funext x;simp [anyCell]
    rw [push,ih b,t,firstGaps a,points,points,gaps,List.filter_append,
      List.length_append,Int.natCast_add,Int.add_mul,Int.add_comm]

theorem zeroTotal (zs : List Nat) : hits zs anyCell=zs.length := by
  induction zs <;> simp_all [hits,anyCell]

theorem oneTotal (h : ∀ i∈xs, hits zs (F i)=D) :
    layer zs anyCell F xs 1=(xs.length : Int)*D := by
  apply firstTotal
  intro i y
  simpa only [anyCell,true_and] using h i y

#print axioms secondTotal
end Window
end Layers
end EndTrim
