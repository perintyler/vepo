import GraphAnchor
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

def allowed (m g : Nat) (G : Nat → Nat → Prop) (x : Nat) :=
  x=stop m g ∨ (∃ i<m, x=anchor m g i) ∨ (∃ i<m, x=other m g i) ∨
    ∃ i j, i<j ∧ j<m ∧ G i j ∧ x=anchor m g j-anchor m g i

theorem otherBand (h : i<m) :
    23*span m g<4*other m g i ∧ other m g i≤6*span m g := by
  have := band (g:=g) h
  unfold other stop
  omega

theorem tiny (a : i<j) (b : j<m) :
    g+1≤anchor m g j-anchor m g i ∧ 4*(anchor m g j-anchor m g i)<span m g := by
  have := band (g:=g) b
  have := band (g:=g) (Nat.lt_trans a b)
  have := gap (m:=m) (g:=g) a
  omega

theorem rangeLaw (h : allowed m g G x) :
    g+1≤x ∧ x≤stop m g ∧
    (4*x<span m g ∨ 4*span m g≤x ∧ 4*x<17*span m g ∨
      23*span m g<4*x ∧ x≤6*span m g ∨ x=stop m g) := by
  have := positive m g
  rcases h with rfl|⟨i,y,rfl⟩|⟨i,y,rfl⟩|⟨i,j,y,z,_,rfl⟩
  · unfold stop;omega
  · have := band (g:=g) y;unfold stop;omega
  · have := otherBand (g:=g) y;unfold stop;omega
  have := tiny (g:=g) y z
  unfold stop;omega

theorem sameSide (a : i<j) (b : j<m) :
    allowed m g G (anchor m g j-anchor m g i) ↔ G i j := by
  constructor
  · have := tiny (g:=g) a b
    rintro (e|⟨r,h,e⟩|⟨r,h,e⟩|⟨u,v,h,k,p,e⟩)
    · unfold stop at e;omega
    · have := band (g:=g) h;omega
    · have := otherBand (g:=g) h;omega
    obtain ⟨rfl,rfl⟩ := identify a b h k e
    exact p
  exact fun h => Or.inr (Or.inr (Or.inr ⟨i,j,a,b,h,rfl⟩))

#print axioms sameSide
end Graph
end Layers
end EndTrim
