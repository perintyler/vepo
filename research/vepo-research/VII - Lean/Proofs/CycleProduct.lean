import CycleScan
namespace Pins

abbrev Sites : List Nat → Type
  | [] => Empty
  | _::ms => Sum Nat (Sites ms)

def graph : (ms : List Nat) → Graph (Sites ms)
  | [] => []
  | m::ms => join (cycle m) (graph ms)

def search : (ms : List Nat) → Tree (Sites ms)
  | [] => .stop
  | m::ms => both (solve m) (search ms)

def bound : List Nat → Nat
  | [] => 1
  | m::ms => 2*m * bound ms

def Odd (ms : List Nat) := ∀ m, m ∈ ms → m%2=1

variable {ms : List Nat}

theorem edgeCount (ms : List Nat) : (graph ms).length = ms.sum := by
  induction ms with
  | nil => rfl
  | cons m ms ih =>
    rw [graph,size,ih]
    simp [cycle]

theorem assemble (h : Odd ms) :
    Family (graph ms) ms.length (bound ms) ∧ 0 < bound ms ∧
    Closes (graph ms) ms.length (search ms) ∧ leaves (search ms) = bound ms := by
  induction ms with
  | nil =>
    exact ⟨⟨fun _ _ => false,fun _ => Nat.le_refl 0,fun i j _ => by have h : i.val < 1 := i.isLt; have r : j.val < 1 := j.isLt; omega⟩,
      Nat.zero_lt_one,fun _ => Nat.zero_le _,rfl⟩
  | cons m ms ih =>
    have o := h m (by simp)
    obtain ⟨f,b,c,s⟩ := ih (fun i u => h i (by simp [u]))
    rw [graph,search,bound,List.length_cons,Nat.add_comm ms.length 1]
    exact ⟨multiply (cycleFamily o) f b,Nat.mul_pos (by omega) b,
      combine (solveCloses o) c,by rw [bothSize,solveSize (by omega),s]⟩

theorem exactTree (h : Odd ms) :
    Closes (graph ms) ms.length (search ms) ∧
    leaves (search ms) = bound ms ∧ nodes (search ms) + 1 = 2 * bound ms ∧
    (∀ m, Covers (graph ms) ms.length m → bound ms ≤ m) ∧
    ∀ t, Closes (graph ms) ms.length t → nodes (search ms) ≤ nodes t := by
  obtain ⟨f,_,c,s⟩ := assemble h
  refine ⟨c,s,by rw [full,s],fun _ => lower f,?_⟩
  intro t p
  have := treeLower f p
  have := full t
  have := full (search ms)
  omega

theorem triangles (t : Nat) :
    let ms := List.replicate t 3
    Closes (graph ms) t (search ms) ∧ leaves (search ms) = 6^t ∧
    ∀ n, Covers (graph ms) t n → 6^t ≤ n := by
  have h : Odd (List.replicate t 3) := by
    intro i m
    have := (List.mem_replicate.mp m).2
    omega
  have eq : bound (List.replicate t 3) = 6^t := by
    clear h
    induction t with
    | zero => rfl
    | succ t ih => rw [List.replicate_succ,bound,ih,Nat.pow_succ,Nat.mul_comm]
  obtain ⟨p,s,_,l,_⟩ := exactTree h
  simpa only [List.length_replicate,eq] using And.intro p (And.intro s l)

theorem optimal (h : Odd ms) :
    (∀ x, ms.length ≤ defect (graph ms) x) ∧
      ∃ x, defect (graph ms) x = ms.length := by
  obtain ⟨⟨f,u,_⟩,b,c,_⟩ := assemble h
  have l (x : Input (Sites ms)) := Nat.le_trans (c x) (valid (x:=x) rfl)
  exact ⟨l,_,Nat.le_antisymm (u ⟨0,b⟩) (l _)⟩

#print axioms exactTree
#print axioms triangles
#print axioms optimal
end Pins
