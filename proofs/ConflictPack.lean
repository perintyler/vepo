import ConflictPath
namespace Envelope
namespace Conflicts
open PairOracle FixedLoss
variable {Q R X I : Type} {m i j k n : Nat} {ps : List Pair} {xs ys : Word}
  {E : Nat → Nat → Prop} {D : Nat → Prop}

open Classes (Inside)
theorem block (xs ys : Word) (s : Inside m (xs++ys)) :
    ∃ ps, Block m xs ys ps ∧ ps.length≤width xs.length ys.length := by
  induction ys generalizing xs with
  | nil =>
    obtain ⟨ps,c,t⟩ := lights (m:=m) (xs:=xs) (by simpa using s)
    exact ⟨ps,c,by simp [width];omega⟩
  | cons x ys ih =>
    cases xs with
    | nil =>
      obtain ⟨ps,c,t⟩ := heavy (m:=m) (ys:=x::ys) s
      exact ⟨ps,c,by simp [width,t,need];omega⟩
    | cons i xs =>
      cases xs with
      | nil =>
        cases ys with
        | nil => exact ⟨_,samePair x i s,by simp [width]⟩
        | cons y ys =>
          have a : Inside m ([i]++[]) := by unfold Inside at *;grind
          have b : Inside m ([]++(x::y::ys)) := by unfold Inside at *;grind
          obtain ⟨ps,c,t⟩ := heavy (m:=m) (ys:=x::y::ys) b
          have g : Block m [i] [] [(i,i)] :=
            ⟨Guaranteed.one m i,by simp [Cover]⟩
          exact ⟨_,merge a b g c,by simp [width,t,need];omega⟩
      | cons j xs =>
        by_cases w : xs=[] ∧ ys.length=1
        · obtain ⟨rfl,t⟩ := w
          obtain ⟨y,rfl⟩ := List.length_eq_one_iff.mp t
          exact ⟨_,path x y i j s,by simp [width]⟩
        have a : Inside m ([i,j]++[x]) := by unfold Inside at *;grind
        have b : Inside m (xs++ys) := by unfold Inside at *;grind
        obtain ⟨ps,c,t⟩ := ih xs b
        refine ⟨_,merge a b (three x i j a) c,?_⟩
        simp only [List.length_append,List.length_cons,List.length_nil]
        simp only [← List.length_eq_zero_iff] at w
        unfold width at *
        split at t <;> split <;> omega

#print axioms block
end Conflicts
end Envelope
