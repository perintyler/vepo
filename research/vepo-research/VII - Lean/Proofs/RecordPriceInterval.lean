import RecordInterval
namespace CutModel
namespace Alignment
open Records

def outerDelta (t l a p w b q r : Word) :=
  delta t w (l++a) (b++r) (l++p) (q++r)

def possiblePrice (i j m n o d f : Nat) (z : Int) :=
  ∃ t l a p w b q r : Word,
    l.length=i ∧ a.length=j ∧ p.length=m ∧ w.length=n ∧ b.length=o ∧ q.length=d ∧ r.length=f ∧
      outerDelta t l a p w b q r=z

theorem outerLaw (t l a p w b q r : Word) :
    outerDelta t l a p w b q r= -2*advantage t l a p w b q r := by
  rw [outerDelta,equation,advantage]
  omega

theorem priceInterval (i j m n o d f : Nat) (z : Int) :
    possiblePrice i j m n o d f z ↔ 2 ∣ z ∧
      -2*(envelope i j m o d f : Int)≤z ∧ z≤2*(envelope i j m d o f : Int) := by
  constructor
  · rintro ⟨t,l,a,p,w,b,q,r,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl⟩
    have x := outerBound t l a p w b q r
    have y := outerBound t l a p w q b r
    rw [outerLaw]
    unfold advantage at *
    omega
  intro h
  obtain ⟨t,l,a,p,w,b,q,r,e,g,u,v,x,y,c,s⟩ :=
    (exactInterval i j m n o d f (-(z/2))).mpr (by omega)
  exact ⟨t,l,a,p,w,b,q,r,e,g,u,v,x,y,c,by rw [outerLaw,s];omega⟩

theorem suffix (n : Nat) (z : Int) :
    possiblePrice 0 1 3 n 1 3 2 z ↔ 2 ∣ z ∧ -6≤z ∧ z≤6 := by
  rw [priceInterval]
  rfl

theorem bothSides (n : Nat) (z : Int) :
    possiblePrice 3 1 3 n 1 3 3 z ↔ 2 ∣ z ∧ -8≤z ∧ z≤8 := by
  rw [priceInterval]
  rfl

#print axioms priceInterval
#print axioms suffix
#print axioms bothSides
end Alignment
end CutModel
