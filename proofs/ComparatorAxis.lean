import ProfileBasis
namespace Comparator
open Shared Shared.Profiles Shared.Profiles.Linear Shared.Profiles.Rect
variable {m : Nat} {ds : List Nat}

abbrev Level (m : Nat) := Fin (m+1)

def cut (y : Level m) : Mask (Level m) := fun x => x.val+y.val<m+1

def tests (m : Nat) := (List.finRange (m+1)).map cut
def proper (m : Nat) := (List.finRange m).map fun i => cut i.succ

theorem flipCut (y : Level m) : cut y (Fin.rev y) := by
  simp [cut,Fin.rev]
  omega

theorem shrinks {y z : Level m} (h : cut y (Fin.rev z)) : y.val≤z.val := by
  simp [cut,Fin.rev] at h
  omega

theorem faithful {y z : Level m} (h : cut y=cut z) : y=z := by
  apply Fin.ext
  exact Nat.le_antisymm (shrinks (by rw [h];exact flipCut _)) (shrinks (by rw [← h];exact flipCut _))

theorem zeroCut (m : Nat) : cut (0 : Level m)=truth _ := by
  funext x
  exact propext (iff_of_true (by simp [cut,x.isLt]) trivial)

theorem listed (y : Level m) : cut y∈tests m := List.mem_map.mpr ⟨y,List.mem_finRange y,rfl⟩

theorem splitList (m : Nat) : tests m=truth _::proper m := by
  simp [tests,proper,List.finRange_succ,zeroCut,Function.comp_def]

theorem allCuts (m : Nat) : reps (tests m) (tests m) := by
  refine ⟨List.pairwise_map.mpr (List.Pairwise.imp (fun d f => d (faithful f))
    (List.nodup_finRange _)),?_⟩
  intro t
  refine ⟨fun h => ⟨h,?_⟩,And.left⟩
  obtain ⟨y,_,rfl⟩ := List.mem_map.mp h
  exact ⟨_,flipCut y⟩

theorem leastRow (m : Nat) : principal (tests m) := by
  intro t h _
  obtain ⟨y,_,rfl⟩ := List.mem_map.mp h
  refine ⟨_,flipCut y,?_⟩
  intro u k p x a
  obtain ⟨z,_,rfl⟩ := List.mem_map.mp k
  have := shrinks p
  unfold cut at *
  omega

theorem required (i : Fin m) : forcedSet (tests m) (cut i.succ) := by
  let x : Level m := ⟨m-(i.val+1),by omega⟩
  let y : Level m := ⟨m-i.val,by omega⟩
  refine ⟨listed _,x,y,?_,?_,?_⟩
  · simp [cut,x];omega
  · simp [cut,y];omega
  intro t h d
  obtain ⟨z,_,rfl⟩ := List.mem_map.mp h
  have ne : z.val≠i.val+1 := fun f => d (congrArg cut (Fin.ext f))
  simp [cut,x,y]
  omega

theorem axis (m : Nat) : basis (tests m) (proper m) := by
  have a := (allCuts m).1
  rw [splitList] at a
  refine ⟨by rw [splitList];simp,⟨Fin.last m,?_⟩,⟨?_,?_,?_⟩,(List.nodup_cons.mp a).2⟩
  · intro t h p
    obtain ⟨y,_,rfl⟩ := List.mem_map.mp h
    simp [cut] at p
    rw [show y=0 from Fin.ext (by simp;omega),zeroCut]
  · intro t h
    rw [splitList]
    exact List.mem_cons_of_mem _ h
  · intro x y p t h
    change t∈tests m at h
    rw [splitList] at h
    rcases List.mem_cons.mp h with rfl|k
    · simp [truth]
    exact p _ k
  intro G b h t k
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp k
  exact must (required i) b h

#print axioms axis
end Comparator
