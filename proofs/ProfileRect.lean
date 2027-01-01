import ProfileAffine
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

namespace Rect
open Linear
variable {Y : Type} {vs ws : List (Mask Y)} {bs : List (Mask X × Mask Y)}

def fits (ts : List (Mask X)) (vs : List (Mask Y)) (bs : List (Mask X × Mask Y)) :=
  ∀ p∈bs, p.1∈ts ∧ p.2∈vs

def rect (p : Mask X × Mask Y) : Mask (X × Y) := fun z => p.1 z.1 ∧ p.2 z.2

def reads (ts : List (Mask X)) (vs : List (Mask Y)) (bs : List (Mask X × Mask Y)) :=
  ∀ a b, (∀ p∈bs, rect p a ↔ rect p b) →
    same (allOf ts) a.1 b.1 ∧ same (allOf vs) a.2 b.2

theorem swap (h : fits ts vs bs) (g : reads ts vs bs) :
    fits vs ts (bs.map Prod.swap) ∧ reads vs ts (bs.map Prod.swap) := by
  constructor
  · intro p m
    obtain ⟨q,t,rfl⟩ := List.mem_map.mp m
    exact (h _ t).symm
  intro a b p
  have k := g a.swap b.swap (fun q m =>
    by simpa only [rect,Prod.fst_swap,Prod.snd_swap,and_comm] using
      p _ (List.mem_map_of_mem (f:=Prod.swap) m))
  exact k.symm

theorem expose (a : forcedSet ts t) (h : fits ts vs bs) (g : reads ts vs bs) (y : Y) :
    ∃ u, (t,u)∈bs ∧ u y := by
  obtain ⟨m,x,z,f,b,p⟩ := a
  apply Classical.byContradiction
  intro d
  have k : ∀ r∈bs, rect r (x,y) ↔ rect r (z,y) := by
    rintro ⟨s,u⟩ e
    by_cases w : s=t
    · subst s
      have n : ¬u y := fun q => d ⟨u,e,q⟩
      simp [rect,n]
    exact and_congr (p s (h _ e).1 w) Iff.rfl
  exact b (((g _ _ k).1 _ m).mp f)

theorem active (a : forcedSet ts t) : t≠truth X := by
  obtain ⟨_,x,y,_,v,_⟩ := a
  rintro rfl
  exact v trivial

theorem double {A : Type} [DecidableEq A] (as' zs : List A)
    (h : as'.Nodup) (p : ∀ t∈as', 2≤zs.count t) : 2*as'.length≤zs.length := by
  induction as' generalizing zs with
  | nil => simp
  | cons t xs ih =>
    obtain ⟨n,d⟩ := List.nodup_cons.mp h
    have y := p t (by simp)
    have b := List.count_pos_iff.mp (show 0<zs.count t by omega)
    have c := List.count_pos_iff.mp (show 0<(zs.erase t).count t by
      rw [List.count_erase_self];omega)
    have z := ih ((zs.erase t).erase t) d (by
      intro x m
      have e : x≠t := by rintro rfl;contradiction
      rw [List.count_erase_of_ne e,List.count_erase_of_ne e]
      exact p x (by simp [m]))
    rw [List.length_erase_of_mem c,List.length_erase_of_mem b] at z
    have := List.count_le_length (a:=t) (l:=zs)
    rw [List.length_cons]
    omega

#print axioms expose
end Rect
end Profiles
end Shared
