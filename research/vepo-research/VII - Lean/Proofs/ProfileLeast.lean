import ProfileAxes
namespace Shared
namespace Profiles
namespace Rect
open Linear
variable {X Y : Type} {ts us : List (Mask X)} {vs ws : List (Mask Y)}
variable {t : Mask X} {u : Mask Y} {r : Mask (X × Y)}

def trivialRows (ts : List (Mask X)) := ∀ x y, same (allOf ts) x y

def admits (ts : List (Mask X)) := ∃ F, least ts F

theorem criterion : admits ts ↔ identifies ts (forcedSet ts) := by
  constructor
  · rintro ⟨_,h⟩
    exact (leastLaw.mp h).2
  exact fun h => ⟨_,leastLaw.mpr ⟨rfl,h⟩⟩

theorem productLeast [Nonempty X] [Nonempty Y] (a : truth X∈ts) (b : truth Y∈vs) :
    admits (cross ts vs) ↔
      (trivialRows ts ∨ (admits ts ∧ bare vs)) ∧
      (trivialRows vs ∨ (admits vs ∧ bare ts)) := by
  rw [criterion]
  constructor
  · intro h
    obtain ⟨x⟩ := ‹Nonempty X›
    obtain ⟨y⟩ := ‹Nonempty Y›
    have l (i j : X) (p : bare vs → same (forcedSet ts) i j) :
        same (allOf ts) i j := by
      refine ((factor a b (i,y) (j,y)).mp (h _ _ ?_)).1
      intro r m
      rcases (axesOnly a b).mp m with ⟨s,d,q,rfl⟩|⟨v,d,q,rfl⟩
      · exact and_congr (p q s d) Iff.rfl
      simp [right,rect,truth]
    have r (i j : Y) (p : bare ts → same (forcedSet vs) i j) :
        same (allOf vs) i j := by
      refine ((factor a b (x,i) (x,j)).mp (h _ _ ?_)).2
      intro r m
      rcases (axesOnly a b).mp m with ⟨s,d,q,rfl⟩|⟨v,d,q,rfl⟩
      · simp [left,rect,truth]
      exact and_congr Iff.rfl (p q v d)
    constructor
    · by_cases q : bare vs
      · exact Or.inr ⟨criterion.mpr (fun i j p => l i j (fun _ => p)),q⟩
      exact Or.inl (fun i j => l i j (fun u => False.elim (q u)))
    by_cases q : bare ts
    · exact Or.inr ⟨criterion.mpr (fun i j p => r i j (fun _ => p)),q⟩
    exact Or.inl (fun i j => r i j (fun u => False.elim (q u)))
  rintro ⟨l,r⟩ x y e
  apply (factor a b x y).mpr
  constructor
  · rcases l with d|⟨v,q⟩
    · exact d _ _
    apply criterion.mp v
    intro t m
    simpa [left,rect,truth] using e _ (liftLeft b m q)
  rcases r with d|⟨v,q⟩
  · exact d _ _
  apply criterion.mp v
  intro u m
  simpa [right,rect,truth] using e _ (liftRight a m q)

#print axioms productLeast
end Rect
end Profiles
end Shared
