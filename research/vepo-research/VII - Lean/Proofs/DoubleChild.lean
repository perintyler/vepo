import DoubleLower
namespace Envelope
namespace DoubleQuery
open QueryDAG Transcript Pool
variable {m a b i j k x y n : Nat} {w : Word} {q : Q} {E : Extension}

def fork (m i j : Nat) : Extension :=
  ⟨fun x => x=top m,fun _ => [i,j]⟩
def allFive (m j : Nat) := [0,twin m,top m,j,0]
def three (m : Nat) := [0,twin m,top m]
def trial (m i j : Nat) : Q := (fork m i j,allFive m j)
def Pair (m i j : Nat) := 0<i ∧ i≤j ∧ j≤m

theorem good (h : Pair m i j) :
    Valid m (trial m i j) := by
  unfold Pair at h
  refine ⟨⟨⟨top m+1,?_⟩,id,?_⟩,?_,?_,by simp [trial,allFive]⟩
  · rintro x rfl;omega
  · intro x f y p
    left
    simp [trial,fork] at p
    unfold vis N;omega
  · rintro x rfl;exact Nat.le_refl _
  simp [Over,trial,allFive,vis,twin,N,fork];omega

abbrev graph (m a i j : Nat) := Path (fork m i j) (row m a)

theorem old (p : Pair m i j) (o : vis m x) :
    graph m a i j x y n ↔ row m a x y n :=
  fromOld (separated (bounded m a) (good p)) o

theorem node (p : Pair m i j) :
    graph m a i j (top m) y n ↔ (y=top m ∧ n=0) ∨
    ∃ k, (row m a i y k ∨ row m a j y k) ∧ n=k+1 := by
  have t : Separate (vis m) (row m a) (fork m i j) :=
    separated (bounded m a) (good p)
  rw [graph,branch t rfl]
  have g : vis m i := by unfold vis N;unfold Pair at p;omega
  have v : vis m j := by unfold vis N;unfold Pair at p;omega
  apply or_congr Iff.rfl
  constructor
  · rintro ⟨x,d,k,b,rfl⟩
    change x ∈ [i,j] at d
    simp at d
    rcases d with rfl|rfl
    · exact ⟨_,.inl ((fromOld t g).mp b),rfl⟩
    exact ⟨_,.inr ((fromOld t v).mp b),rfl⟩
  rintro ⟨k,r|r,rfl⟩
  · exact ⟨i,List.mem_cons_self,k,.old r,rfl⟩
  exact ⟨j,List.mem_cons_of_mem _ List.mem_cons_self,k,.old r,rfl⟩

theorem visibleOnly (h : row m a x y n) (z : vis m y) : y=x := by
  unfold row vis hub tip sink at *
  grind

theorem disjoint (p : Pair m i j) (o : vis m x) (r : graph m a i j x y n)
    (z : vis m y ∨ y=top m) : y=x := by
  have b := (old p o).mp r
  have := (bounded m a).row _ _ _ b
  rcases z with e|rfl
  · exact visibleOnly b e
  unfold top at *
  omega

#print axioms good
end DoubleQuery
end Envelope
