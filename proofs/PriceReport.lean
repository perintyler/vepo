import PriceDecoder
import PriceSharp
namespace Envelope
namespace Pricing
open Prices Cells
variable {I : Nat → Prop} {H : Row} {s u v : Word} {j : Nat} {z : Int}
  {xs : List Seed} {read : Oracle}

def report (read : Oracle) (xs : List Seed) (s u v : Word) :=
  (answer read xs s u v).eraseDups

theorem reportLaw (c : Book I H xs) (b : s ≠ []) (x : u ⊆ s) (y : v ⊆ s)
    (a : CorrectOn H read (queries xs s u v)) :
    (j,z) ∈ report read xs s u v ↔ SignedFace.Face I H s u v j z := by
  rw [report,List.mem_eraseDups,exact c b x y a]

theorem nodup (read xs s u v) : (report read xs s u v).Nodup := by
  suffices aux : ∀ n, ∀ l : List (Nat × Int), l.length=n → l.eraseDups.Nodup from aux _ _ rfl
  intro n
  induction n using Nat.strongRecOn with
  | ind n ih =>
    rintro l rfl
    cases l with
    | nil => exact List.nodup_nil
    | cons x l =>
      rw [List.eraseDups_cons,List.nodup_cons]
      exact ⟨by simp,ih _ (Nat.lt_succ_of_le (List.length_filter_le ..)) _ rfl⟩

def seeds : List Seed := [⟨0,[3,4],5⟩,⟨1,[3,3,4],6⟩,⟨2,[3,4,4],6⟩]
def observed : Oracle := fun w =>
  if w=[3,4,3] then (1,6) else if w=[3,3,4,3] then (1,7) else (0,10)

theorem baseScores (e : Seed) (m : e ∈ seeds) : Best (model false) e.input e.label e.score := by
  simp only [seeds,List.mem_cons,List.not_mem_nil,or_false] at m
  rcases m with rfl|rfl|rfl <;> constructor
  all_goals first
    | solve | simp [Sum,model,Duel.Data.row,Duel.Data.restrict,Atomic.trio,tight]
    | intro d n h
      simp [Sum,model,Duel.Data.row,Duel.Data.restrict,Atomic.trio,tight] at h
      simp [Before];grind

theorem sampleBook : Book inputs (model false) seeds := by
  constructor
  · intro e m
    have t := baseScores e m
    refine ⟨⟨?_,⟨?_,_,t⟩,?_⟩,t⟩
    · simp [seeds] at m
      rcases m with rfl|rfl|rfl <;> simp [Over,inputs,Duel.Data.visible]
    · simp [seeds] at m
      rcases m with rfl|rfl|rfl <;> decide
    intro x h
    have := Cells.visible h
    simp [inputs,Duel.Data.visible] at this
    simp [seeds] at m
    rcases m with rfl|rfl|rfl <;> simp_all
  intro x i h
  obtain ⟨_,_,e⟩ := reached h
  simp [Duel.Data.restrict,Atomic.trio] at e
  simp [seeds]
  grind

theorem observations : CorrectOn (model false) observed (queries seeds [3,4] [3] []) := by
  intro w m
  rw [show queries seeds [3,4] [3] [] = [[3,4,3],[3,3,4,3],[3,4,4,3]] by decide] at m
  simp at m
  rcases m with rfl|rfl|rfl <;> constructor
  all_goals first
    | solve | simp [observed,Sum,model,Duel.Data.row,Duel.Data.restrict,Atomic.trio,tight]
    | intro d n h
      simp [Sum,model,Duel.Data.row,Duel.Data.restrict,Atomic.trio,tight] at h
      simp [observed,Before];grind

theorem changedOwner :
    (seeds.map Seed.label).Nodup ∧
    prices observed seeds [3,4] [3] [] = [(1,1),(1,1),(0,4)] ∧
    answer observed seeds [3,4] [3] [] = [(1,1),(1,1)] ∧
    report observed seeds [3,4] [3] [] = [(1,1)] := by decide

#print axioms reportLaw
#print axioms changedOwner
end Pricing
end Envelope
