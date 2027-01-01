import WindowPair
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

variable {zs : List Nat} {F : Nat → Nat → Prop}

def noTriple (zs : List Nat) (F : Nat → Nat → Prop) (xs : List Nat) :=
  ∀ ys∈picks 3 xs, ∀ x∈zs, ¬∀ i∈ys, F i x

theorem pairExact (a : ∀ i∈xs, hits zs (F i)=D)
    (b : pairsCorrect zs F A K xs) :
    avoid zs anyCell F xs+(xs.length : Int)*D=zs.length+(points A xs : Int)*K ↔
      noTriple zs F xs := by
  have t := sharp (xs:=zs) (is:=xs) (A:=anyCell) (F:=F) (n:=2)
  rw [truncation,alternating,alternating,alternating,secondTotal b,oneTotal a,
    zeroLayer,zeroTotal,sign,sign,sign,Int.neg_neg,layerEmpty] at t
  simp only [weight,hitZero,anyCell,true_and] at t
  unfold noTriple
  rw [← t]
  omega

#print axioms pairExact
end Window
end Layers
end EndTrim
