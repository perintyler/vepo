import Meet
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

def same (F : Family X) (x y : X) := ∀ t, F t → (t x ↔ t y)
def allOf (ts : List (Mask X)) : Family X := fun t => t∈ts
def identifies (ts : List (Mask X)) (F : Family X) :=
  ∀ x y, same F x y → same (allOf ts) x y
def inside (ts : List (Mask X)) (F : Family X) := ∀ t, F t → t∈ts

def live (t : Mask X) := ∃ x, t x
def maximal (ts : List (Mask X)) (t : Mask X) (x : X) :=
  ¬t x ∧ ∀ u∈ts, Sub t u → ¬u x → u=t

def core (ts : List (Mask X)) : Family X :=
  fun t => t∈ts ∧ live t ∧ ∃ x, maximal ts t x

def generates (ts : List (Mask X)) (F : Family X) :=
  ∀ t∈ts, live t → ∀ x, (∀ u, F u → Sub t u → u x) → t x

theorem climb (ts : List (Mask X)) (h : ¬t x) :
    ∃ u, (u=t ∨ u∈ts) ∧ Sub t u ∧ maximal ts u x := by
  induction ts generalizing t with
  | nil => exact ⟨t,.inl rfl,fun _ a => a,h,by simp⟩
  | cons v ts ih =>
    obtain ⟨u,b,s,m,n⟩ := ih h
    by_cases p : Sub u v ∧ ¬v x
    · obtain ⟨w,d,k,l,g⟩ := ih p.2
      refine ⟨w,Or.inr (List.mem_cons.mpr d),fun i a => k i (p.1 i (s i a)),l,?_⟩
      intro z e f r
      rcases List.mem_cons.mp e with rfl|j
      · exact funext fun i => propext ⟨k i,f i⟩
      exact g _ j f r
    refine ⟨u,b.imp_right (List.mem_cons_of_mem _),s,m,?_⟩
    intro z e f r
    rcases List.mem_cons.mp e with rfl|j
    · exact False.elim (p ⟨f,r⟩)
    exact n _ j f r

theorem byCore (b : inside ts F) :
    generates ts F ↔ ∀ t, core ts t → F t := by
  constructor
  · intro h t a
    obtain ⟨x,p,k⟩ := a.2.2
    apply Classical.byContradiction
    intro d
    apply p
    apply h _ a.1 a.2.1
    intro u v r
    exact Classical.byContradiction fun z => d (k _ (b u v) r z ▸ v)
  intro f t b a x h
  apply Classical.byContradiction
  intro d
  obtain ⟨u,l,r,m⟩ := climb ts d
  have k : u∈ts := l.elim (fun z => z.symm ▸ b) id
  obtain ⟨y,v⟩ := a
  exact m.1 (h u (f _ ⟨k,⟨y,r _ v⟩,x,m⟩) r)

#print axioms byCore
end Profiles
end Shared
