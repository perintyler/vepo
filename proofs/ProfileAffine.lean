import ProfileWidth
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

namespace Linear

def truth (X : Type) : Mask X := fun _ => True

def nonconstant (ts us : List (Mask X)) :=
  us.Nodup ∧ ∀ t, t∈us ↔ t∈ts ∧ live t ∧ t≠truth X

def affine (ts : List (Mask X)) (fs : List (Feature X)) :=
  decodes ts ((fun _ => 1)::fs)

theorem one : indicator (truth X)=(fun _ => 1) := by
  funext x
  simp [indicator,truth]

theorem extend (fs : List (Feature X)) :
    affine ts fs ↔ decodes (truth X::ts) ((fun _ => 1)::fs) := by
  constructor
  · intro g t m
    rcases List.mem_cons.mp m with rfl|m
    · rw [one];exact .feature (by simp)
    exact g _ m
  exact fun g t m => g _ (List.mem_cons_of_mem _ m)

theorem augment [Nonempty X] (v : nonconstant ts us) :
    reps (truth X::ts) (truth X::us) := by
  have a : truth X∉us := fun m => ((v.2 _).mp m).2.2 rfl
  refine ⟨List.nodup_cons.mpr ⟨a,v.1⟩,?_⟩
  intro t
  by_cases e : t=truth X
  · subst t
    obtain ⟨x⟩ := ‹Nonempty X›
    simp [show live (truth X) from ⟨x,trivial⟩]
  simp [v.2,e]

theorem vary (ts : List (Mask X)) : ∃ us, nonconstant ts us := by
  classical
  obtain ⟨us,r,k⟩ := existsReps ts
  refine ⟨us.filter (fun t => decide (t≠truth X)),r.filter _,?_⟩
  simp [k,and_assoc]

theorem augmentClosed (p : closed ts) : closed (truth X::ts) := by
  intro a b
  obtain ⟨c,g⟩ := p a b
  refine ⟨c,?_⟩
  intro s m
  rcases List.mem_cons.mp m with rfl|e
  · simp [truth]
  exact g _ e

theorem affineWidth [Nonempty X] (p : principal (truth X::ts))
    (a : nonconstant ts us) (k : Nat) :
    (∃ fs, affine ts fs ∧ fs.length≤k) ↔ us.length≤k := by
  have h := augment a
  constructor
  · rintro ⟨fs,d,l⟩
    have := (sharp h (peeling h p)).2 _ ((extend fs).mp d)
    simp only [List.length_cons] at this
    omega
  intro g
  refine ⟨us.map indicator,(extend _).mpr ?_,by simpa using g⟩
  simpa only [List.map_cons,one] using upper h

theorem meetAffine [Nonempty X] (p : closed ts) (a : nonconstant ts us) (k : Nat) :
    (∃ fs, affine ts fs ∧ fs.length≤k) ↔ us.length≤k :=
  affineWidth (closure (augmentClosed p)) a k

#print axioms meetAffine
end Linear
end Profiles
end Shared
