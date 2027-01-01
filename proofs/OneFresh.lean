import FullPrefix
namespace Envelope
namespace Prefix
open Copies MaxKey

def edge : Row := fun x c n => x < 2 ∧ (x=c ∧ n=0 ∨ x=0 ∧ c=1 ∧ n=1)
def shown (x : Nat) := x<2

theorem bound : Bound shown edge 2 :=
  ⟨fun _ a => a,fun _ _ _ a => ⟨a.1,by unfold edge at a;omega⟩⟩

theorem unit : UnitRows shown edge := by
  refine ⟨fun _ a => ⟨a,.inl ⟨rfl,rfl⟩⟩,?_⟩
  unfold edge
  intros;omega

theorem strict : Strict edge shown := by
  simp [Strict,Above,Reach,edge]
  intros;omega

variable {E : Extension} {w : Word} {x c : Nat}

theorem toZero (l : Legal shown E) (s : Separate shown edge E) (a : Arms.Size E 1)
    (r : Reach (Path E edge) x 0) (p : Reach (Path E edge) x 1) :
    dist (Path E edge) x 0 ≤ dist (Path E edge) x 1 := by
  obtain ⟨k,t⟩ := r
  have u := shortest p
  cases t with
  | old h =>
    unfold edge at h
    have z : x=0 := by omega
    subst x
    have e := distIs (G:=Path E edge) (.old (unit.refl 0 (by decide : 0 < 2)))
      (fun _ _ => Nat.zero_le _)
    omega
  | self f => exact False.elim (s.1 0 (by decide : 0<2) f)
  | @step x y _ n f m t =>
    have d : shown y := by
      obtain ⟨_,rank,g⟩ := l
      rcases g x f y m with b|⟨q,z⟩
      · exact b
      obtain ⟨xs,h,cover⟩ := a
      have ne : x ≠ y := by intro eq;subst x;omega
      have nd : ([x,y] : Word).Nodup := by simp [ne]
      have := nd.length_le_of_subset (l₂:=xs) (by
        intro v a
        simp at a
        rcases a with rfl|rfl
        · exact cover _ f
        exact cover _ q)
      simp at this
      omega
    have e := (fromOld s d).mp t
    unfold edge at e
    have z := (shortest (show Reach (Path E edge) x 0 from ⟨_,.step f m t⟩)).2 _ (.step f m t)
    rcases (branch s f).mp u.1 with ⟨eq,_⟩|⟨_,_,_,_,_⟩
    · exact False.elim (s.1 1 (by decide : 1<2) (eq.symm ▸ f))
    omega

theorem preference (l : Legal shown E) (s : Separate shown edge E) (a : Arms.Size E 1)
    (r : Common (Path E edge) w 0) (p : Common (Path E edge) w 1) :
    cost (Path E edge) w 0 ≤ cost (Path E edge) w 1 := by
  induction w with
  | nil => exact Nat.le_refl _
  | cons x w ih =>
    have z := toZero l s a (r x (by simp)) (p x (by simp))
    exact Nat.add_le_add z (ih (fun _ h => r _ (List.mem_cons_of_mem _ h))
      (fun _ h => p _ (List.mem_cons_of_mem _ h)))

theorem classify (l : Legal shown E) (s : Separate shown edge E) (a : Arms.Size E 1)
    (len : 2 ≤ w.length) (m : 0 ∈ w) :
    Picks (Path E edge) w c ↔ Common (Path E edge) w c ∧
      (c=0 ∨ ¬ Common (Path E edge) w 0) := by
  have two {i} (p : Common (Path E edge) w i) : i=0 ∨ i=1 := by
    obtain ⟨_,h⟩ := (visible s (by decide : 0<2)).mp (p _ m)
    unfold edge at h
    omega
  rw [pick len]
  constructor
  · rintro ⟨t,g⟩
    refine ⟨t,?_⟩
    rcases two t with rfl|rfl
    · exact .inl rfl
    right
    intro z
    have := preference l s a z t
    have h := g 0 z
    unfold Before at h
    omega
  rintro ⟨t,b⟩
  refine ⟨t,?_⟩
  intro i y
  rcases two t with rfl|rfl <;> rcases two y with rfl|rfl
  · exact .inr ⟨rfl,Nat.le_refl _⟩
  · have := preference l s a t y
    unfold Before
    omega
  · exact False.elim ((b.resolve_left (by decide)) y)
  exact .inr ⟨rfl,Nat.le_refl _⟩

#print axioms classify
end Prefix
end Envelope
