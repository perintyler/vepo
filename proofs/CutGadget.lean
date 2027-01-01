import CutBounded
namespace CutModel
namespace Selector
open Residue

def u (k j : Nat) := k+2*j
def v (k j : Nat) := k+2*j+1
def a (k j : Nat) := k+2*2^k+2*j
def b (k j : Nat) := k+2*2^k+2*j+1

def bit (x : Bool) : Int := if x then 1 else 0

def base (k j : Nat) : List File :=
  [⟨a k j,u k j,fun t x => bit x-1+bit t*(1-bit x)⟩,
   ⟨a k j,v k j,fun t y => -bit t*bit y⟩,
   ⟨b k j,u k j,fun t x => bit t*(1-bit x)⟩]

def mismatch (j i : Nat) (t : Bool) := t != j.testBit i

def links (k j i : Nat) : List File :=
  [⟨a k j,i,fun z t => if mismatch j i t then 1+bit z else 0⟩,
   ⟨b k j,i,fun z t => if mismatch j i t then -bit z else 0⟩]

def block (k j : Nat) := base k j ++ (List.range k).flatMap (links k j)
def files (k : Nat) := (List.range (2^k)).flatMap (block k)

def dist (j : Nat) (x : Bits) : List Nat → Nat
  | [] => 0
  | i::is => if mismatch j i (x i) then dist j x is+1 else dist j x is

def charge (p q r s : Bool) (d : Nat) :=
  bit p-1+bit r*(1-bit p)-bit r*bit q+bit s*(1-bit p)+(d : Int)*(1+bit r-bit s)

theorem add (fs gs : List File) (x : Bits) :
    price (fs++gs) x=price fs x+price gs x := by
  induction fs with
  | nil => simp [price]
  | cons f fs ih => rw [List.cons_append,price,price,ih,Int.add_assoc]

theorem contribution (k j : Nat) (x : Bits) (is : List Nat) :
    price (is.flatMap (links k j)) x =
      (dist j x is : Int)*(1+bit (x (a k j))-bit (x (b k j))) := by
  induction is with
  | nil => simp [price,dist]
  | cons i is ih =>
    rw [List.flatMap_cons,add,ih,links,price,price,price,dist]
    simp only
    split <;> simp [Int.add_mul] <;> omega

theorem blockLaw (k j : Nat) (x : Bits) :
    price (block k j) x=charge (x (u k j)) (x (v k j)) (x (a k j)) (x (b k j))
      (dist j x (List.range k)) := by
  rw [block,add,contribution,base,price,price,price,price,charge]
  simp only [Int.neg_mul]
  omega

#print axioms blockLaw
end Selector
end CutModel
