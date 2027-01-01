import CutBatch
namespace CutModel
deriving instance DecidableEq for Pin

namespace Flow

abbrev Seen := Pin → Bool
abbrev Edges := List Arc
abbrev src := Pin.fixed true
abbrev dst := Pin.fixed false

def crosses (s : Seen) (e : Arc) := s e.a && !s e.b && decide (0<e.w)

def pick (s : Seen) : Edges → Option (Arc × Edges)
  | [] => none
  | e::es => if crosses s e then some (e,es)
             else (pick s es).map fun (f,fs) => (f,e::fs)

variable {s : Seen} {es fs : Edges} {e : Arc}

theorem takeOne (a : pick s es=some (e,fs)) :
    crosses s e=true ∧ es.length=fs.length+1 ∧
    ∀ x h, cost x h es=cost x h (e::fs) := by
  induction es generalizing fs with
  | nil => simp [pick] at a
  | cons f gs ih =>
    rw [pick] at a
    split at a
    · cases a
      exact ⟨by assumption,rfl,fun _ _ => rfl⟩
    obtain ⟨⟨g,rs⟩,p,q⟩ := Option.map_eq_some_iff.mp a
    cases q
    obtain ⟨b,l,z⟩ := ih p
    refine ⟨b,by simp [l],?_⟩
    intro x h
    rw [cost,z x h,cost,cost,cost]
    omega

theorem nonneg (es : Edges) (x h : Bits) : 0≤cost x h es := by
  induction es with
  | nil => exact Int.le_refl _
  | cons e es ih => rw [cost,fee];split <;> omega

theorem zero (a : pick s es=none) (p : s src=true) (q : s dst=false) :
    let x : Bits := fun i => s (.var i)
    let h : Bits := fun i => s (.aux i)
    (∀ i, side x h i=s i) ∧ cost x h es=0 := by
  let x : Bits := fun i => s (.var i)
  let h : Bits := fun i => s (.aux i)
  have j (i : Pin) : side x h i=s i := by
    cases i with
    | fixed b => cases b <;> first | exact p.symm | exact q.symm
    | _ => rfl
  refine ⟨j,?_⟩
  induction es with
  | nil => rfl
  | cons e es ih =>
    rw [pick] at a
    split at a
    · contradiction
    rename_i c
    rw [cost,ih (Option.map_eq_none_iff.mp a),fee,j,j]
    unfold crosses at c
    cases u : s e.a <;> cases v : s e.b <;> simp [u,v] at c <;> simp [c]

#print axioms takeOne
#print axioms zero
end Flow
end CutModel
