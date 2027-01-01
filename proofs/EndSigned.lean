import EndWords
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

def outputs (ms : List Bool) (a b d : Nat) := texts (pad a++ms++pad b) d

def amount (ms : List Bool) (a b d : Nat) : Int := (outputs ms a b d).length

theorem trimCount {l r : Nat} (m : l≤a) (n : r≤b) :
    hits (outputs ms a b d) (Feasible (explain ms a b d) l r)=amount ms l r d := by
  let xs := (outputs ms a b d).filter fun w => decide (Feasible (explain ms a b d) l r w)
  let ys := (outputs ms l r d).map (restore a b l r)
  have e (w : Word) : w∈xs ↔ w∈ys := by
    simp only [xs,ys,outputs,List.mem_filter,decide_eq_true_eq,List.mem_map,textLaw,
      trimLaw m n]
    refine ⟨fun h => h.2,fun h => ⟨?_,h⟩⟩
    exact padded.mpr (relax ((trimLaw m n).mpr h) m n)
  have x : xs.Nodup := List.Pairwise.filter _ (unique ..)
  have y : ys.Nodup := List.Pairwise.map _ (fun _ _ h z => h (restoreInj z)) (unique ..)
  have u := x.length_le_of_subset (show xs⊆ys from fun _ h => (e _).mp h)
  have v := y.length_le_of_subset (show ys⊆xs from fun _ h => (e _).mpr h)
  have z : xs.length=(outputs ms l r d).length :=
    (Nat.le_antisymm u v).trans (List.length_map _)
  exact congrArg Int.ofNat z

def signed (ms : List Bool) (a b d : Nat) :=
  amount ms a (b+1) d + amount ms (a+1) b d -
  amount ms (a+1) (b+1) d - amount ms a b d

theorem signedLaw :
    signed ms a b d=change (explain ms (a+1) (b+1) d) (outputs ms (a+1) (b+1) d) a b := by
  rw [change,trimCount (Nat.le_succ _) (Nat.le_refl _),
    trimCount (Nat.le_refl _) (Nat.le_succ _),trimCount (Nat.le_refl _) (Nat.le_refl _),
    trimCount (Nat.le_succ _) (Nat.le_succ _)]
  rfl

theorem bothEnds (h : d≤min (a+1) (b+1)) :
    signed ms a b d=hits (outputs ms (a+1) (b+1) d)
      (Both (explain ms (a+1) (b+1) d) a b) := by
  rw [signedLaw]
  apply full
  rintro x i j ⟨k,v,e,_,_⟩
  omega

#print axioms bothEnds
end EndTrim
