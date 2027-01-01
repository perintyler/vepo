import LiteralToggle
namespace Envelope
namespace LiteralTest
namespace Toggle
open Duel Leaves Prune

def ext (q : Nat) := Literal V (bud 2 1) (row q)

theorem graph (q : Nat) : Legal V (bud 2 1) ∧ Separate V (row q) (bud 2 1) :=
  ⟨legalGrow (baseRoom V 2) (by simp [Over,Vis,V]),sep (limit q) (lateGrow (baseRoom V 2))⟩

theorem arms (q d k : Nat) :
    Sum (ext q) [1,2,2] d k ↔
    (d=0 ∧ k=5) ∨ (d=1 ∧ (k=q+2 ∨ k=q+q+2 ∨ k=q+q+q+2)) := by
  have a : V 1 := rfl
  simp only [ext,Sum,original (graph q).2 a,newRow (limit q) a,row,V]
  constructor
  · rintro ⟨u,v,f,⟨x,y,m,⟨s,t,h,e,rfl⟩,rfl⟩,rfl⟩
    have b (n : Nat)
        (p : (d=2 ∧ n=0) ∨ (d=1 ∧ n=1) ∨
          ∃ j, (True ∧ (d=0 ∧ j=1 ∨ d=1 ∧ j=q)) ∧ n=j+1) :
        (d=0 ∧ n=2) ∨ (d=1 ∧ (n=1 ∨ n=q+1)) := by
      clear m h
      rcases p with z|z|⟨j,r,l⟩
      · omega
      · exact Or.inr ⟨z.1,Or.inl z.2⟩
      omega
    have := b _ m
    have w := b _ h
    clear h m
    omega
  rintro (⟨rfl,rfl⟩|⟨rfl,l⟩)
  · exact ⟨1,4,by simp,⟨2,2,Or.inr (Or.inr ⟨1,by simp⟩),
      ⟨2,0,Or.inr (Or.inr ⟨1,by simp⟩),rfl,rfl⟩,rfl⟩,rfl⟩
  rcases l with rfl|rfl|rfl
  · exact ⟨q,2,by simp,⟨1,1,by simp,⟨1,0,by simp,rfl,rfl⟩,rfl⟩,rfl⟩
  · exact ⟨q,q+2,by simp,⟨1,q+1,by simp,⟨q+1,0,Or.inr (Or.inr ⟨q,by simp⟩),rfl,rfl⟩,
      by omega⟩,by omega⟩
  exact ⟨q,q+q+2,by simp,⟨q+1,q+1,Or.inr (Or.inr ⟨q,by simp⟩),
    ⟨q+1,0,Or.inr (Or.inr ⟨q,by simp⟩),rfl,rfl⟩,by omega⟩,by omega⟩

theorem mixed :
    Best (ext 2) [1,2,2] 1 4 ∧ Best (ext 4) [1,2,2] 0 5 ∧ ¬Equivalent V (row 2) (row 4) := by
  have l : Best (ext 2) [1,2,2] 1 4 := by
    simp only [Best,arms,Before]
    refine ⟨by decide,?_⟩
    intros;omega
  have r : Best (ext 4) [1,2,2] 0 5 := by
    simp only [Best,arms,Before]
    refine ⟨by decide,?_⟩
    intros;omega
  refine ⟨l,r,?_⟩
  intro z
  have f : (bud 2 1).fresh 2 := by simp [bud,grow,empty]
  have o : Over (Vis V (bud 2 1)) [1,2,2] := by simp [Over,Vis,V,f]
  obtain ⟨_,m,t⟩ := ((z _ (graph 2).1 (graph 2).2 (graph 4).2 _ o).2.1 1).mp
    ⟨by decide,4,l⟩
  have := (unique t r).1
  contradiction

#print axioms mixed
end Toggle
end LiteralTest
end Envelope
