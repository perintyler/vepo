import CutReverse
namespace CutModel
namespace Flow

def search (s : Seen) (es : Edges) : Result :=
  if s dst then .push dst es
  else match _a : pick s es with
    | none => .close (fun i => s (.var i)) (fun i => s (.aux i))
    | some (e,fs) => rewind e (search (mark s e.b) fs)
termination_by es.length
decreasing_by have := (takeOne _a).2.1; omega

theorem searchLaw (s : Seen) (es : Edges) (p : s src=true) : Valid s es (search s es) := by
  rw [search]
  split
  · rename_i a
    exact ⟨a,fun _ _ => by simp [flag,side]⟩
  rename_i q
  split
  · rename_i a
    obtain ⟨b,c⟩ := zero a p (Bool.eq_false_iff.mpr q)
    exact ⟨fun i h => (b i).trans h,c⟩
  rename_i e fs a
  exact rewindLaw a (searchLaw _ fs (by simp [mark,p]))
termination_by es.length
decreasing_by
  rename_i heq
  have := (takeOne heq).2.1
  omega

def start : Seen := fun p => decide (p=src)

def Outcome (es : Edges) : Result → Prop
  | .close x h => cost x h es=0
  | .push _ fs => ∀ x h, cost x h es=cost x h fs+1

theorem augment (es : Edges) : Outcome es (search start es) := by
  have g := searchLaw start es (by simp [start])
  generalize search start es=r at *
  cases r with
  | close x h => exact g.2
  | push p fs =>
    obtain ⟨u,v⟩ := g
    have t : p=src := of_decide_eq_true u
    subst p
    exact v

#print axioms augment
end Flow
end CutModel
