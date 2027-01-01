import ProfileSpan
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

namespace Linear

noncomputable def indicator (t : Mask X) : Feature X :=
  fun x => @ite Rat (t x) (Classical.propDecidable _) 1 0

def decodes (ts : List (Mask X)) (fs : List (Feature X)) :=
  ∀ t∈ts, Span fs (indicator t)

def reps (ts us : List (Mask X)) := us.Nodup ∧ ∀ t, t∈us ↔ t∈ts ∧ live t

def isolate (ts : List (Mask X)) :=
  ∀ us : List (Mask X), us⊆ts → us≠[] → ∃ t∈us, ∃ x, t x ∧ ∀ s∈us, s x → s=t

variable {fs : List (Feature X)}

theorem lower (r : ts.Nodup) (p : isolate ts) (d : decodes ts fs) :
    ts.length ≤ fs.length := by
  classical
  generalize l : ts.length=n
  induction n using Nat.strongRecOn generalizing ts fs with
  | ind n ih =>
    by_cases e : ts=[]
    · simp [e] at l;omega
    obtain ⟨t,m,x,b,u⟩ := p ts (fun _ h => h) e
    have v : indicator t x≠0 := by simp [indicator,b]
    obtain ⟨gs,w,y⟩ := drop (d _ m) v
    have z : isolate (ts.erase t) :=
      fun us sub => p us (fun _ a => List.erase_subset (sub a))
    have a : decodes (ts.erase t) gs := by
      intro s k
      have g := List.erase_subset k
      have o : ¬s x := fun h => (r.not_mem_erase (a:=t)) (u s g h ▸ k)
      exact y _ (d _ g) (by simp [indicator,o])
    have g := List.length_erase_of_mem m
    have : 0<ts.length := List.length_pos_iff.mpr e
    have := ih (ts.erase t).length (by omega) (r.erase t) z a rfl
    omega

theorem upper (a : reps ts us) : decodes ts (us.map indicator) := by
  intro t m
  by_cases b : live t
  · exact .feature (List.mem_map.mpr ⟨t,(a.2 t).mpr ⟨m,b⟩,rfl⟩)
  have z : indicator t=(fun _ => 0) := by
    funext x
    simp [indicator,show ¬t x from fun g => b ⟨x,g⟩]
  rw [z]
  exact .zero

theorem sharp (a : reps ts us) (p : isolate us) :
    decodes ts (us.map indicator) ∧ ∀ fs, decodes ts fs → us.length≤fs.length :=
  ⟨upper a,fun _ d => lower a.1 p (fun t m => d t ((a.2 t).mp m).1)⟩

#print axioms sharp
end Linear
end Profiles
end Shared
