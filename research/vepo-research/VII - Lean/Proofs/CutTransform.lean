import BitScaling
import StairSharp
namespace Multilinear
namespace Cut
open Staircase Shared.Profiles.Linear
variable {p q n k d : Nat} {x y s t : Word} {f g : Signal} {fs : List Signal}

def cube : Nat → List Word
  | 0 => [[]]
  | n+1 => (cube n).map (false::·) ++ (cube n).map (true::·)

theorem member : x∈cube n ↔ x.length=n := by
  induction n generalizing x with
  | zero => simp [cube]
  | succ n ih =>
    cases x with
    | nil => simp [cube]
    | cons b x => cases b <;> simp [cube,ih]

theorem distinct (n : Nat) : (cube n).Nodup := by
  induction n with
  | zero => simp [cube]
  | succ n ih =>
    rw [cube,List.nodup_append]
    refine ⟨List.pairwise_map.mpr (List.Pairwise.imp
      (fun v h => v (List.cons.inj h).2) ih),List.pairwise_map.mpr
      (List.Pairwise.imp (fun v h => v (List.cons.inj h).2) ih),?_⟩
    rintro x m y l e
    obtain ⟨z,_,rfl⟩ := List.mem_map.mp m
    obtain ⟨u,_,rfl⟩ := List.mem_map.mp l
    cases e

def table (f : Signal) : Matrix Word Word := fun x y => f (x++y)
def size (x : Word) := x.count true

theorem support (p q d : Nat) (f : Signal) :
    degreeLE (p+q) d f ↔ bounded size size (cube p) (cube q) d (table (coeff f)) := by
  rw [degreeLaw]
  constructor
  · intro h x m y l g
    exact h _ (by simp [member.mp m,member.mp l]) (by rwa [List.count_append])
  intro h s m g
  have l : s.take p∈cube p := member.mpr (by rw [List.length_take];omega)
  have r : s.drop p∈cube q := member.mpr (by rw [List.length_drop];omega)
  have e : size (s.take p)+size (s.drop p)=s.count true := by
    rw [size,size,← List.count_append,List.take_append_drop]
  have a := h _ l _ r (by omega)
  rwa [table,List.take_append_drop] at a

theorem coeffSplit (f : Signal) (s t : Word) :
    coeff f (s++t)=coeff (fun y => coeff (fun x => f (x++y)) s) t := by
  induction s generalizing f with
  | nil => rfl
  | cons b s ih =>
    cases b
    · exact ih (branch f false)
    exact ih (delta f)

#print axioms support
#print axioms coeffSplit
end Cut
end Multilinear
