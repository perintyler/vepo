import ComparatorAxis
namespace Comparator
open Shared Shared.Profiles Shared.Profiles.Linear Shared.Profiles.Rect
variable {m : Nat} {ds : List Nat}

abbrev Grid : List Nat → Type
  | [] => Unit
  | m::ds => Level m × Grid ds

def pass : (ds : List Nat) → Grid ds → Mask (Grid ds)
  | [] => fun _ _ => True
  | m::ds => fun y x => cut (m:=m) y.1 x.1 ∧ pass ds y.2 x.2

def states : (ds : List Nat) → List (Grid ds)
  | [] => [()]
  | m::ds => (List.finRange (m+1)).flatMap fun i => (states ds).map fun x => (i,x)

def allTests (ds : List Nat) := (states ds).map (pass ds)

def origin : (ds : List Nat) → Grid ds
  | [] => ()
  | _::ds => (0,origin ds)

def batch : (ds : List Nat) → List (Grid ds)
  | [] => []
  | m::ds => ((List.finRange m).map fun i => (i.succ,origin ds)) ++
    ((batch ds).map fun x => (0,x))

def volume : List Nat → Nat
  | [] => 1
  | m::ds => (m+1)*volume ds

theorem allStates (x : Grid ds) : x∈states ds := by
  induction ds with
  | nil => cases x;exact List.mem_singleton.mpr rfl
  | cons m ds ih =>
    exact List.mem_flatMap.mpr ⟨x.1,List.mem_finRange _,List.mem_map.mpr ⟨x.2,ih _,rfl⟩⟩

theorem expand (m : Nat) (ds : List Nat) :
    allTests (m::ds)=cross (tests m) (allTests ds) := by
  simp [allTests,states,tests,cross,List.map_flatMap,List.flatMap_map,Function.comp_def,pass]
  rfl

theorem always (ds : List Nat) : pass ds (origin ds)=truth _ := by
  induction ds with
  | nil => rfl
  | cons m ds ih =>
    funext x
    simp [pass,origin,zeroCut,ih,truth]

theorem buildBatch (m : Nat) (ds : List Nat) :
    (batch (m::ds)).map (pass (m::ds))=
      joinAxes (proper m) ((batch ds).map (pass ds)) := by
  simp [batch,pass,proper,joinAxes,Function.comp_def,always,zeroCut,left,right]
  rfl

theorem good (ds : List Nat) : basis (allTests ds) ((batch ds).map (pass ds)) := by
  induction ds with
  | nil =>
    change basis [truth Unit] []
    refine ⟨by simp,⟨(),by simp⟩,⟨?_,?_,?_⟩,by simp⟩
    · simp [inside,allOf]
    · intro x y _;cases x;cases y;exact fun _ _ => Iff.rfl
    simp [allOf]
  | cons m ds ih =>
    rw [expand,buildBatch]
    exact basisProduct (axis m) ih

theorem size (ds : List Nat) : (batch ds).length=ds.sum := by
  induction ds with
  | nil => rfl
  | cons m ds ih => simp [batch,ih]

theorem exactTests (ds : List Nat) :
    reps (allTests ds) (allTests ds) ∧ principal (allTests ds) ∧
    (allTests ds).length=volume ds := by
  induction ds with
  | nil =>
    change reps [truth Unit] [truth Unit] ∧ principal [truth Unit] ∧ 1=1
    refine ⟨⟨by simp,?_⟩,?_,rfl⟩
    · simp [live,truth]
    intro t h _
    obtain rfl := List.mem_singleton.mp h
    refine ⟨(),trivial,?_⟩
    intro u m
    obtain rfl := List.mem_singleton.mp m
    exact fun _ _ _ => trivial
  | cons m ds ih =>
    rw [expand,lengthCross,ih.2.2]
    exact ⟨crossReps (allCuts m) ih.1,principalCross (leastRow m) ih.2.1,
      by simp [tests,volume]⟩

#print axioms good
#print axioms exactTests
end Comparator
