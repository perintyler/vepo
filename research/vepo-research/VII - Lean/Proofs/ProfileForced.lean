import ProfileCore
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

def privatePair (ts : List (Mask X)) (t : Mask X) :=
  ∃ x y, t x ∧ ¬t y ∧ ∀ u∈ts, u≠t → (u x ↔ u y)

def forcedSet (ts : List (Mask X)) : Family X := fun t => t∈ts ∧ privatePair ts t

def least (ts : List (Mask X)) (F : Family X) :=
  inside ts F ∧ identifies ts F ∧ ∀ G, inside ts G → identifies ts G → ∀ t, F t → G t

theorem enough (h : generates ts F) : identifies ts F := by
  have step (i j : X) (p : ∀ u, F u → u i → u j) (t : Mask X) (m : t∈ts) (a : t i) :
      t j := h t m ⟨i,a⟩ j (fun u b r => p _ b (r i a))
  intro x y a t m
  exact ⟨step x y (fun u b => (a u b).mp) t m,step y x (fun u b => (a u b).mpr) t m⟩

theorem useCore (ts : List (Mask X)) : identifies ts (core ts) :=
  enough ((byCore (fun _ (a : core ts _) => a.1)).mpr (fun _ a => a))

theorem must (a : forcedSet ts t) (b : inside ts F) (h : identifies ts F) : F t := by
  obtain ⟨m,x,y,u,v,e⟩ := a
  apply Classical.byContradiction
  intro d
  have z : same F x y := fun r p => e _ (b r p) (fun f => d (f ▸ p))
  exact v ((h x y z _ m).mp u)

theorem forcedLaw :
    forcedSet ts t ↔ ∀ G, inside ts G → identifies ts G → G t := by
  refine ⟨fun a _ b h => must a b h,?_⟩
  intro a
  have m := a (allOf ts) (fun _ h => h) (fun _ _ h => h)
  refine ⟨m,?_⟩
  apply Classical.byContradiction
  intro k
  have g := a (fun u => u∈ts ∧ u≠t) (fun _ h => h.1)
  apply absurd (g ?_).2
  · exact fun z => z rfl
  intro x y p u b
  by_cases d : u=t
  · subst u
    constructor
    · intro l
      exact Classical.byContradiction fun r => k ⟨x,y,l,r,fun _ i e => p _ ⟨i,e⟩⟩
    intro l
    exact Classical.byContradiction fun r => k ⟨y,x,l,r,fun _ i e => (p _ ⟨i,e⟩).symm⟩
  exact p u ⟨b,d⟩

theorem leastLaw : least ts F ↔ F=forcedSet ts ∧ identifies ts (forcedSet ts) := by
  constructor
  · rintro ⟨b,h,k⟩
    have e : F=forcedSet ts :=
      funext fun t => propext ⟨fun m => forcedLaw.mpr (fun G p q => k G p q t m),
        fun a => must a b h⟩
    exact ⟨e,e ▸ h⟩
  rintro ⟨rfl,h⟩
  exact ⟨fun _ a => a.1,h,fun _ b g _ a => must a b g⟩

#print axioms leastLaw
end Profiles
end Shared
