import ConflictLower
namespace Envelope
namespace Conflicts
open PairOracle FixedLoss
variable {Q R X I : Type} {m i j k n : Nat} {ps : List Pair} {xs ys : Word}
  {E : Nat → Nat → Prop} {D : Nat → Prop}

open Classes (Inside)

def Block (m : Nat) (xs ys : Word) (ps : List Pair) :=
  Guaranteed.Good m (xs++ys) ps ∧ Cover ys 2 ps

theorem merge {us vs : Word} {qs : List Pair} (a : Inside m (xs++ys)) (b : Inside m (us++vs))
    (p : Block m xs ys ps) (q : Block m us vs qs) :
    Block m (xs++us) (ys++vs) (ps++qs) := by
  have g := Guaranteed.combine a b p.1 q.1
  have s : (xs++us)++(ys++vs) ⊆ (xs++ys)++(us++vs) := by
    intro i t; simp only [List.mem_append] at *;grind
  refine ⟨⟨fun i r => g.1 _ (s r),fun i r j t => g.2 i (s r) j (s t)⟩,?_⟩
  intro i r
  rw [add]
  rcases List.mem_append.mp r with l|l
  · exact Nat.le_trans (p.2 _ l) (Nat.le_add_right _ _)
  exact Nat.le_trans (q.2 _ l) (Nat.le_add_left _ _)

theorem heavy (s : Inside m ys) :
    ∃ ps, Block m [] ys ps ∧ ps.length=need ys.length 2 := by
  obtain ⟨c,e⟩ := batchLaw 2 ys
  refine ⟨_,⟨⟨fun i r => Nat.le_trans (by decide : 1≤2) (c i r),?_⟩,c⟩,e⟩
  intro i r j _ u
  exact Nat.le_trans (c i r) (upper _ (s i r) u)

theorem lights (s : Inside m xs) :
    ∃ ps, Block m xs [] ps ∧ ps.length≤xs.length := by
  obtain ⟨c,e⟩ := Guaranteed.suiteLaw xs s
  exact ⟨_,⟨by simpa using c,by simp [Cover]⟩,by rw [e];omega⟩

theorem three (x i j : Nat) (s : Inside m ([i,j]++[x])) :
    Block m [i,j] [x] [(x,i),(x,j)] := by
  have u : [i,j]++[x] ⊆ [x,i,j] := by intro a h;simp at *;grind
  have g := Guaranteed.triple x i j (m:=m) (by
    intro a h;apply s;simp at *;grind)
  exact ⟨⟨fun a h => g.1 a (u h),fun a h b t => g.2 a (u h) b (u t)⟩,
    by simp [Cover,hits]⟩

#print axioms merge
end Conflicts
end Envelope
