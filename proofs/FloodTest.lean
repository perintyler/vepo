import FloodReach
namespace Envelope
namespace SearchWidth
open Edits Atomic Capping Duel.Data Winners Guarded
variable {ids ts : Word} {T U V R : Table} {j k B : Nat} {q : Query}

def top (ids ts : Word) (T : Table) : Nat :=
  (0 :: ids.flatMap (fun i => ts.map fun j => (T i j).getD 0)).max (by simp)

theorem bound (l : top ids ts T ≤ B) : Small ids ts B T := by
  rintro i j n ⟨m,e⟩
  simp [Duel.Data.restrict] at e
  apply Nat.le_trans _ l
  exact List.le_max_of_mem (List.mem_cons_of_mem _
    (List.mem_flatMap.mpr ⟨i,m,List.mem_map.mpr ⟨j,e.1,by simp [e.2]⟩⟩))

def equal (ids ts : Word) (T U : Table) := (diffs ids ts T U).isEmpty

theorem equalLaw : equal ids ts T U = true ↔ Agree ids ts T U := by
  rw [equal,List.isEmpty_iff,List.eq_nil_iff_forall_not_mem]
  simp [diffLaw,Agree]

def test (q : Query) (ids ts : Word) (T U : Table) (k : Nat) :=
  let B := max (top ids ts T) (top ids ts U) + 1
  ts.eraseDups.all fun j =>
    (found q ids ts B k j T).any (equal ids ts (Atomic.select T U [j]))

theorem testLaw (c : Guarded.Correct q) :
    test q ids ts T U k = true ↔ Linked ids ts k T U := by
  simp only [test,List.all_eq_true,List.mem_eraseDups,List.any_eq_true,equalLaw]
  constructor
  · intro a
    apply decompose.mpr
    intro j m
    have r := Atomic.project (sound c (a j m)) (Edits.refl _ _ _) j
    have e : Atomic.select T T [j] = T := by funext i y;simp [Atomic.select]
    have f : Atomic.select T (Atomic.select T U [j]) [j] = Atomic.select T U [j] := by
      funext i y
      by_cases h : y=j <;> simp [Atomic.select,h]
    rwa [e,f] at r
  intro w j m
  have y := (Capping.cutoff (bound (Nat.le_max_left _ _)) (bound (Nat.le_max_right _ _))).mp w
  exact across c m y (Edits.refl _ _ _) (start _ _ _ _ _ _ _)

#print axioms testLaw
end SearchWidth
end Envelope
