import CopyRestore
namespace CutModel
namespace Transport
open Allocation

def port (p : Pin) (z : Int) : Net :=
  if 0≤z then ⟨0,[⟨p,.fixed false,z.toNat⟩]⟩
  else ⟨z,[⟨.fixed true,p,(-z).toNat⟩]⟩

def gate (e : Ticket) : Net :=
  ⟨-(e.n : Int),[⟨.fixed true,.var e.i,e.n⟩,⟨.var e.i,.aux e.j,e.n⟩]⟩

def fees (s t : Volume) : List Nat → Net
  | [] => ⟨0,[]⟩
  | i::is => merge (port (.var i) (s i)) (merge (port (.aux i) (t i)) (fees s t is))

def supplyNet : List Ticket → Net
  | [] => ⟨0,[]⟩
  | e::es => merge (gate e) (supplyNet es)

def network (vs : List Nat) (es : List Ticket) (s t : Volume) :=
  merge (fees s t vs) (supplyNet es)

theorem portLaw (p : Pin) (z : Int) (x y : Bits) :
    value (port p z) x y=part (side x y p) z := by
  unfold port
  split <;> cases e : side x y p <;>
    simp [value,cost,part,fee,e,show side x y (.fixed false)=false from rfl,
      show side x y (.fixed true)=true from rfl] <;> omega

theorem gateLaw (e : Ticket) (x y : Bits) :
    value (gate e) x y= -part (x e.i && y e.j) e.n := by
  cases h : x e.i <;> cases k : y e.j <;> simp [gate,value,part,fee,side,cost,h,k] <;> omega

theorem priceLaw (vs : List Nat) (es : List Ticket) (s t : Volume) (x y : Bits) :
    value (network vs es s t) x y=slack vs es s t x y := by
  have a : value (fees s t vs) x y=mass s x vs+mass t y vs := by
    induction vs with
    | nil => rfl
    | cons i is ih =>
      rw [fees,combine,combine,portLaw,portLaw,ih,mass,mass]
      simp only [side]
      omega
  have b : value (supplyNet es) x y= -forced x y es := by
    induction es with
    | nil => rfl
    | cons e es ih => rw [supplyNet,combine,ih,gateLaw,forced];omega
  rw [network,combine,a,b,slack,Int.sub_eq_add_neg]

#print axioms priceLaw
end Transport
end CutModel
