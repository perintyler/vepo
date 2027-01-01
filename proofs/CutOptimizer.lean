import CutBranch
namespace CutModel

def candidates (fs : List File) (D : SetList) :=
  (worlds D).map (branch fs D)

def available (fs : List File) (D : SetList) :=
  (prepare (restrict fs D Flow.probe)).isSome

def optimize (fs : List File) (D : SetList) :=
  if available fs D then choose (price fs) (candidates fs D) else none

theorem branchesCount (fs : List File) (D : SetList) :
    (candidates fs D).length = 2^D.length := by
  simp [candidates,population]

theorem availableLaw (fs : List File) (D : SetList) :
    available fs D=true ↔ Balanced (delete (signs fs) D) := by
  rw [available,Option.isSome_iff_ne_none,ne_eq,reject,restrictLaw,pinLaw,Classical.not_not]

theorem failure (fs : List File) (D : SetList) :
    optimize fs D=none ↔ ¬ Balanced (delete (signs fs) D) := by
  rw [optimize,← availableLaw]
  split
  · rename_i e
    have p : 0<(candidates fs D).length := by rw [branchesCount];exact Nat.two_pow_pos _
    simp [e,noChoice,List.ne_nil_of_length_pos p]
  simp_all

theorem optimum {fs : List File} {D : SetList} {y : Bits} (a : optimize fs D=some y) :
    Best (price fs) y := by
  unfold optimize at a
  split at a
  · rename_i h
    intro x
    obtain ⟨v,t,p⟩ := coversPins D x
    exact Int.le_trans (least a _ (List.mem_map_of_mem t)) (branchLaw ((availableLaw ..).mp h) p)
  contradiction

theorem optimalPins (fs : List File) :
    ∃ D x, Minimum (signs fs) D ∧ optimize fs D=some x ∧ Best (price fs) x := by
  obtain ⟨D,h⟩ := total fs
  cases e : optimize fs D with
  | none => exact False.elim (((failure ..).mp e) h.2.1)
  | some x => exact ⟨D,x,h,e,optimum e⟩

#print axioms failure
#print axioms optimum
#print axioms optimalPins
end CutModel
