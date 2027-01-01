import ReplayPair
namespace Shared
namespace Replay
open Schedule Profiles.Linear

def all : List Query := [(false,false),(false,true),(true,false),(true,true)]
def tests := all.map (fun q x => ok x q)
def together := [(false,false),(true,true)].map (fun q x => ok x q)
def single (q : Query) : Group State (Query → Bool) := (fun m => m q,[fun x => ok x q])
def independentGroups := all.map single
def sharedGroup : Group State Bool := (id,tests)
def receipt (x : State) (m : Query → Bool) := all.map fun q => acquire (m q) (ok x q)

def switches (a b c d : Bool) : Query → Bool
  | (false,false) => a
  | (false,true) => b
  | (true,false) => c
  | (true,true) => d

def options := [false,true]
def patterns := options.flatMap fun a => options.flatMap fun b =>
  options.flatMap fun c => options.map fun d => switches a b c d
def common := options.map fun a (_ : Query) => a
def listRows (ms : List (Query → Bool)) := ms.flatMap fun m => all.map fun x => receipt x m

theorem exhaustive (m : Query → Bool) : m∈patterns := by
  have e : m=switches (m (false,false)) (m (false,true)) (m (true,false)) (m (true,true)) := by
    funext q
    obtain ⟨a,b⟩ := q
    cases a <;> cases b <;> rfl
  have h (b : Bool) : b∈options := by cases b <;> decide
  exact List.mem_flatMap.mpr ⟨_,h _,List.mem_flatMap.mpr ⟨_,h _,List.mem_flatMap.mpr
    ⟨_,h _,List.mem_map.mpr ⟨_,h _,e.symm⟩⟩⟩⟩

theorem receiptLaw {w : List (Option Bool)} {ms : List (Query → Bool)} :
    w∈listRows ms ↔ ∃ m∈ms, ∃ x, receipt x m=w := by
  have h (x : State) : x∈all := by
    obtain ⟨a,b⟩ := x
    cases a <;> cases b <;> decide
  simp [listRows,h]

theorem exactRows : (listRows patterns).eraseDups.length=42 ∧
    (listRows common).eraseDups.length=5 := by decide

#print axioms exactRows
#print axioms exhaustive
end Replay
end Shared
