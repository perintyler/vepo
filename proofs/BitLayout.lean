import BitProduct
namespace Multilinear

variable {m n b k : Nat} {f g : Signal} {x y : Word}

open Comparator Comparator.Literal

def readLevel (b : Nat) (r : Bool) (x : Word) : Level (2^b-1) :=
  ⟨min (choices (side r x)) (2^b-1),by omega⟩

theorem readLaw (p : x.length=2*b) (r : Bool) :
    (readLevel b r x).val=choices (side r x) := by
  have z := bound (side r x)
  rw [width _ _ p] at z
  exact Nat.min_eq_left (by omega)

theorem readsBits (p : x.length=2*b) (r : Bool) :
    encode b (readLevel b r x).val=side r x := by
  rw [readLaw p]
  have h := Comparator.Literal.unique (side r x)
  rw [width _ _ p] at h
  exact h

def endpoints (b : Nat) (r : Bool) : (n : Nat) → Word → File (2^b-1) n
  | 0,_ => ()
  | n+1,x => (readLevel b r (x.take (2*b)),endpoints b r n (x.drop (2*b)))

noncomputable def bit (p : Prop) : Rat :=
  @ite Rat p (Classical.propDecidable _) 1 0

theorem andBit (p q : Prop) : bit (p ∧ q)=bit p*bit q := by
  by_cases a : p <;> by_cases c : q <;> simp [bit,a,c]

theorem oneCut (p : x.length=2*b) :
    bit (cut (readLevel b true x) (readLevel b false x))=test b x := by
  have q : cut (readLevel b true x) (readLevel b false x) ↔ total x<2^b := by
    simp only [cut,readLaw p,total,levels]
  by_cases h : total x<2^b <;> simp [bit,q,h,test]

theorem agrees (p : x.length=2*(n*b)) :
    bit (pass (List.replicate n (2^b-1)) (endpoints b true n x) (endpoints b false n x))=
      product (List.replicate n b) x := by
  induction n generalizing x with
  | zero => exact ite_eq_left trivial
  | succ n ih =>
    rw [Nat.succ_mul n b] at p
    change bit (cut (readLevel b true (x.take (2*b))) (readLevel b false (x.take (2*b))) ∧
      pass (List.replicate n (2^b-1)) (endpoints b true n (x.drop (2*b)))
        (endpoints b false n (x.drop (2*b))))=_
    rw [andBit,oneCut (by rw [List.length_take];omega),
        ih (by rw [List.length_drop];omega),List.replicate_succ,product]

noncomputable def filePass (b k : Nat) : Signal :=
  fun x => bit (clean (2^b) (physical b k (endpoints b false (ends k) x)
    (endpoints b true (ends k) x)))

theorem law (p : x.length=4*k*b) :
    filePass b k x=product (List.replicate (2*k) b) x := by
  rw [filePass,actual,agrees,twice]
  rw [twice,p]
  grind

#print axioms readsBits
#print axioms law
end Multilinear
