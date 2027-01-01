import ProfileForced
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

def minimumRow (ts : List (Mask X)) (t : Mask X) (a : X) :=
  t a ∧ ∀ u∈ts, u a → Sub t u

def principal (ts : List (Mask X)) := ∀ t∈ts, live t → ∃ a, minimumRow ts t a

def joint (ts : List (Mask X)) (a b c : X) := ∀ u∈ts, u c ↔ u a ∧ u b
def closed (ts : List (Mask X)) := ∀ a b, ∃ c, joint ts a b c

theorem closure (p : closed ts) : principal ts := by
  intro t mt h
  have build (us : List (Mask X)) (r : us⊆ts) (m : t∈ts) : ∃ a, minimumRow us t a := by
    induction us with
    | nil =>
      obtain ⟨x,k⟩ := h
      exact ⟨x,k,by simp⟩
    | cons u us ih =>
      obtain ⟨a,k,l⟩ := ih (fun _ b => r (List.mem_cons_of_mem _ b))
      by_cases d : Sub t u
      · refine ⟨a,k,?_⟩
        intro v e
        rcases List.mem_cons.mp e with rfl|b
        · exact fun _ => d
        exact l _ b
      have e : ∃ b, t b ∧ ¬u b := Classical.byContradiction fun no => d
        (fun b z => Classical.byContradiction fun f => no ⟨b,z,f⟩)
      obtain ⟨b,z,f⟩ := e
      obtain ⟨c,g⟩ := p a b
      refine ⟨c,(g t m).mpr ⟨k,z⟩,?_⟩
      intro v w y
      have q := (g v (r w)).mp y
      rcases List.mem_cons.mp w with rfl|w
      · exact False.elim (f q.2)
      exact l _ w q.1
  exact build ts (fun _ h => h) mt

theorem required (p : core ts t) (a : X) (k : minimumRow ts t a)
    (h : ∀ x, maximal ts t x → ∃ c, joint ts a x c) : privatePair ts t := by
  obtain ⟨m,_,x,z⟩ := p
  obtain ⟨b,r⟩ := h x z
  refine ⟨a,b,k.1,fun i => z.1 ((r _ m).mp i).2,?_⟩
  intro u g d
  rw [r u g]
  exact ⟨fun i => ⟨i,Classical.byContradiction fun e => d (z.2 u g (k.2 u g i) e)⟩,And.left⟩

theorem exactCondition :
    (∀ t, core ts t → privatePair ts t) ↔
    ∀ F, inside ts F → (identifies ts F ↔ generates ts F) := by
  constructor
  · intro a F b
    exact ⟨fun h => (byCore b).mpr fun t k => must ⟨k.1,a t k⟩ b h,enough⟩
  intro e t k
  apply (show forcedSet ts t → privatePair ts t from And.right)
  exact forcedLaw.mpr fun F b h => (byCore b).mp ((e F b).mp h) t k

theorem fixedBatch (p : closed ts) (b : inside ts F) :
    identifies ts F ↔ ∀ t, core ts t → F t := by
  rw [← byCore b]
  apply exactCondition.mp _ _ b
  intro t k
  obtain ⟨a,g⟩ := closure p t k.1 k.2.1
  exact required k a g (fun x _ => p a x)

#print axioms exactCondition
#print axioms fixedBatch
end Profiles
end Shared
