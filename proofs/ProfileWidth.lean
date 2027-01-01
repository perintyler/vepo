import ProfileBound
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

namespace Linear

theorem top (ts : List (Mask X)) (e : ts≠[]) :
    ∃ t∈ts, ∀ u∈ts, Sub t u → u=t := by
  induction ts with
  | nil => contradiction
  | cons x xs ih =>
    by_cases o : xs=[]
    · subst xs
      exact ⟨x,by simp,by simp⟩
    obtain ⟨t,m,f⟩ := ih o
    by_cases a : Sub t x
    · refine ⟨x,by simp,?_⟩
      intro u b k
      rcases List.mem_cons.mp b with rfl|b
      · rfl
      have s := f _ b (fun i p => k i (a i p))
      subst u
      exact funext fun i => propext ⟨a i,k i⟩
    refine ⟨t,List.mem_cons_of_mem _ m,?_⟩
    intro u v g
    rcases List.mem_cons.mp v with rfl|l
    · contradiction
    exact f _ l g

theorem peeling (a : reps ts us) (p : principal ts) : isolate us := by
  intro vs sub e
  obtain ⟨t,m,k⟩ := top vs e
  obtain ⟨r,y⟩ := (a.2 t).mp (sub m)
  obtain ⟨x,b,f⟩ := p t r y
  exact ⟨t,m,x,b,fun u v w => k u v (f u ((a.2 u).mp (sub v)).1 w)⟩

theorem existsReps (ts : List (Mask X)) : ∃ us, reps ts us := by
  classical
  induction ts with
  | nil => exact ⟨[],by simp [reps]⟩
  | cons x xs ih =>
    obtain ⟨us,d,k⟩ := ih
    by_cases a : live x
    · by_cases b : x∈us
      · refine ⟨us,d,?_⟩
        have p := ((k x).mp b).1
        intro t
        rw [k,List.mem_cons]
        exact ⟨fun g => ⟨Or.inr g.1,g.2⟩,
          fun g => ⟨g.1.elim (fun e => e.symm ▸ p) id,g.2⟩⟩
      refine ⟨x::us,List.nodup_cons.mpr ⟨b,d⟩,?_⟩
      intro t
      by_cases e : t=x
      · subst t;simp [a]
      simp [e,k]
    refine ⟨us,d,?_⟩
    intro t
    by_cases e : t=x
    · subst t;simp [k,a]
    simp [e,k]

theorem width (p : principal ts) (a : reps ts us) (k : Nat) :
    (∃ fs, decodes ts fs ∧ fs.length≤k) ↔ us.length≤k := by
  obtain ⟨h,g⟩ := sharp a (peeling a p)
  exact ⟨fun ⟨fs,d,l⟩ => Nat.le_trans (g fs d) l,fun l => ⟨_,h,by simpa using l⟩⟩

#print axioms width
end Linear
end Profiles
end Shared
