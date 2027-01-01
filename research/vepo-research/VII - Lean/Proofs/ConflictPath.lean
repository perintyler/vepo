import ConflictBlocks
namespace Envelope
namespace Conflicts
open PairOracle FixedLoss
variable {Q R X I : Type} {m i j k n : Nat} {ps : List Pair} {xs ys : Word}
  {E : Nat → Nat → Prop} {D : Nat → Prop}

open Classes (Inside)
theorem enrich (a : Inside m ys) (g : Guaranteed.Good m xs ps) (v : Cover ys 2 ps) :
    Block m xs ys ps := by
  refine ⟨⟨?_,?_⟩,v⟩
  · intro i p
    rcases List.mem_append.mp p with h|h
    · exact g.1 i h
    exact Nat.le_trans (by decide : 1≤2) (v i h)
  intro i p j q z
  by_cases t : i ∈ ys
  · exact Nat.le_trans (v i t) (upper _ (a i t) z)
  by_cases u : j ∈ ys
  · rw [gapSymm]
    exact Nat.le_trans (v j u) (upper _ (a j u) (Ne.symm z))
  exact g.2 _ ((List.mem_append.mp p).resolve_right t) _
    ((List.mem_append.mp q).resolve_right u) z

theorem path (x y i j : Nat) (s : Inside m ([i,j]++[x,y])) :
    Block m [i,j] [x,y] [(x,i),(x,y),(y,j)] := by
  apply enrich (fun a t => s _ (List.mem_append.mpr (.inr t)))
  · constructor
    · intro a t;simp [hits] at *;grind
    intro a t b u z
    have v := s a (List.mem_append.mpr (.inl t))
    have w := s b (List.mem_append.mpr (.inl u))
    have d : oracle m a (x,i) ≠ oracle m b (x,i) ∧
        oracle m a (y,j) ≠ oracle m b (y,j) := by
      simp [oracle,bit,Scalar.privateID] at v w t u ⊢
      grind
    rw [gap,gap,ite_eq_right d.1,gap,ite_eq_right d.2]
    omega
  intro a t;simp [hits] at *;grind

theorem samePair (x i : Nat) (s : Inside m ([i]++[x])) :
    Block m [i] [x] [(x,i),(x,i)] := by
  apply enrich (fun a t => s _ (List.mem_append.mpr (.inr t)))
  · constructor
    · simp [Cover,hits]
    simp
  simp [Cover,hits]

#print axioms path
end Conflicts
end Envelope
