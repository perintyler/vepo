import BranchScanGroup
namespace Envelope
namespace HistoryBranchTest
open HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

def plan (s : Pattern n) := queries s true ++ queries s false

def steps (s : Pattern n) (b : Bool) := if side s b=[] then 0 else 1

def budget (s : Pattern n) := steps s true + steps s false

theorem amount (s : Pattern n) : (plan s).length=budget s := by
  simp only [plan,budget,steps,queries,List.length_append]
  split <;> split <;> simp

theorem solution (s : Pattern n) :
    Cert HistoryBranchRaw.raw s (budget s) := by
  refine ⟨plan s,?_,?_,Nat.le_of_eq (amount s)⟩
  · intro w p
    rcases List.mem_append.mp p with h|h
    · exact safe s true w h
    exact safe s false w h
  intro t e
  have a := (group s t true).mp fun w m => e w (List.mem_append_left _ m)
  have b := (group s t false).mp fun w m => e w (List.mem_append_right _ m)
  funext i
  cases h : s i
  · exact b i h
  exact a i h

def sameBit (n : Nat) (b : Bool) : Pattern n := fun _ => b

theorem extreme (s : Pattern n) (o : Over (HistoryBranchClass.allowed n) w) :
    ∃ b, HistoryBranchRaw.raw s w=HistoryBranchRaw.raw (sameBit n b) w := by
  by_cases h : HistoryBranchRaw.test s w
  · refine ⟨false,(HistoryBranchRaw.law _ _ o).mpr ?_⟩
    exact ⟨fun _ => antitone (by simp [Below,sameBit]) h,fun _ => h⟩
  refine ⟨true,(HistoryBranchRaw.law _ _ o).mpr ?_⟩
  exact ⟨fun a => False.elim (h a),antitone (by simp [Below,sameBit])⟩

theorem stepsLe (s : Pattern n) (b : Bool) : steps s b ≤ 1 := by
  unfold steps
  split <;> decide

theorem uniform (n : Nat) (b : Bool) : budget (sameBit n b) ≤ 1 := by
  have h (d : Bool) := stepsLe (sameBit n b) d
  have a : steps (sameBit n b) (!b)=0 := by simp [steps,side,sameBit]
  unfold budget
  cases b <;> simp_all

#print axioms amount
#print axioms solution
#print axioms extreme
#print axioms stepsLe
#print axioms uniform
end HistoryBranchTest
end Envelope
