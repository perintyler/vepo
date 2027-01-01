import RecordSigns
namespace CutModel
namespace Records
open Residue

def exampleFiles (k : Nat) := compile (Selector.files k)

theorem recordSharp (k : Nat) :
    let ds := exampleFiles k
    Minimum (signs (read ds)) (List.range k) ∧
    (∀ w, Width (Best (total ds)) w ↔ 2^(k+1)≤w) ∧
    Limited (Selector.interface k) (2^(k+1)-1) (Best (total ds)) (Best (price [])) ∧
    ¬Traces (Selector.interface k) (Best (total ds)) (Best (price [])) := by
  simp only [exampleFiles,unchanged,preserve]
  exact ⟨(Selector.sharp k).1,(Selector.sharp k).2,Selector.short k,Selector.distinguish k⟩

theorem parity (xs ys target : Word) (a b : Nat)
    (p : Pins.Lines.Cost xs target a) (q : Pins.Lines.Cost ys target b)
    (h : xs.length%2=ys.length%2) : a%2=b%2 := by
  obtain ⟨_,_,_,u⟩ := p
  obtain ⟨_,_,_,v⟩ := q
  omega

theorem necessary (f : Energy) (ds : List Doc) (c r : Int)
    (h : ∀ x, total ds x=c+r*f x) (x y : Bits) (a : f x=f y+1) : r%2=0 := by
  have m := noOdd ds x y
  rw [h,h,a,Int.mul_add,Int.mul_one] at m
  omega

#print axioms recordSharp
#print axioms necessary
end Records
end CutModel
