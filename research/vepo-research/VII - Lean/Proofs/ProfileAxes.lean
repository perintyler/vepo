import ProfileMultiply
namespace Shared
namespace Profiles
namespace Rect
open Linear
variable {X Y : Type} {ts us : List (Mask X)} {vs ws : List (Mask Y)}
variable {t : Mask X} {u : Mask Y} {r : Mask (X × Y)}

def bare (ts : List (Mask X)) := ∃ x, ∀ t∈ts, t x → t=truth X

def left (t : Mask X) (Y : Type) := rect (t,truth Y)

def right (X : Type) (u : Mask Y) := rect (truth X,u)

theorem liftLeft (b : truth Y∈vs) (p : forcedSet ts t) (q : bare vs) :
    forcedSet (cross ts vs) (left t Y) := by
  obtain ⟨m,x,z,c,d,e⟩ := p
  obtain ⟨y,f⟩ := q
  refine ⟨membership.mpr ⟨_,m,_,b,rfl⟩,(x,y),(z,y),⟨c,trivial⟩,fun a => d a.1,?_⟩
  intro s k g
  obtain ⟨i,h,j,l,rfl⟩ := membership.mp k
  by_cases a : j y
  · have v := f j l a
    exact and_congr (e i h (fun w => g (by rw [v,w];rfl))) Iff.rfl
  simp [rect,a]

theorem liftRight (a : truth X∈ts) (p : forcedSet vs u) (q : bare ts) :
    forcedSet (cross ts vs) (right X u) := by
  obtain ⟨m,y,z,c,d,e⟩ := p
  obtain ⟨x,f⟩ := q
  refine ⟨membership.mpr ⟨_,a,_,m,rfl⟩,(x,y),(x,z),⟨trivial,c⟩,fun h => d h.2,?_⟩
  intro s k g
  obtain ⟨i,h,j,l,rfl⟩ := membership.mp k
  by_cases b : i x
  · have v := f i h b
    exact and_congr Iff.rfl (e j l (fun w => g (by rw [v,w];rfl)))
  simp [rect,b]

theorem axesOnly (a : truth X∈ts) (b : truth Y∈vs) :
    forcedSet (cross ts vs) r ↔
      (∃ t, forcedSet ts t ∧ bare vs ∧ left t Y=r) ∨
      (∃ u, forcedSet vs u ∧ bare ts ∧ right X u=r) := by
  constructor
  · rintro ⟨m,⟨x,y⟩,⟨z,w⟩,c,d,e⟩
    obtain ⟨s,h,v,l,rfl⟩ := membership.mp m
    by_cases f : s z
    · have n : ¬v w := fun p => d ⟨f,p⟩
      have g : s=truth X := by
        apply Classical.byContradiction
        intro i
        have ne : right X v≠rect (s,v) :=
          fun k => i (equal ⟨_,c.1⟩ ⟨_,c.2⟩ k.symm).1
        exact n (((e _ (membership.mpr ⟨_,a,_,l,rfl⟩) ne).mp ⟨trivial,c.2⟩).2)
      subst s
      refine Or.inr ⟨v,⟨l,y,w,c.2,n,?_⟩,⟨x,?_⟩,rfl⟩
      · intro u k p
        have ne : right X u≠rect (truth X,v) :=
          fun j => p (equal ⟨_,c.1⟩ ⟨_,c.2⟩ j.symm).2.symm
        simpa [right,rect,truth] using e _ (membership.mpr ⟨_,a,_,k,rfl⟩) ne
      intro t k p
      apply Classical.byContradiction
      intro i
      have ne : rect (t,v)≠rect (truth X,v) :=
        fun j => i (equal ⟨x,p⟩ ⟨_,c.2⟩ j).1
      exact n (((e _ (membership.mpr ⟨_,k,_,l,rfl⟩) ne).mp ⟨p,c.2⟩).2)
    have g : v=truth Y := by
      apply Classical.byContradiction
      intro i
      have ne : left s Y≠rect (s,v) :=
        fun k => i (equal ⟨_,c.1⟩ ⟨_,c.2⟩ k.symm).2
      exact f (((e _ (membership.mpr ⟨_,h,_,b,rfl⟩) ne).mp ⟨c.1,trivial⟩).1)
    subst v
    refine Or.inl ⟨s,⟨h,x,z,c.1,f,?_⟩,⟨y,?_⟩,rfl⟩
    · intro t k p
      have ne : left t Y≠rect (s,truth Y) :=
        fun j => p (equal ⟨_,c.1⟩ ⟨_,c.2⟩ j.symm).1.symm
      simpa [left,rect,truth] using e _ (membership.mpr ⟨_,k,_,b,rfl⟩) ne
    intro u k p
    apply Classical.byContradiction
    intro i
    have ne : rect (s,u)≠rect (s,truth Y) :=
      fun j => i (equal ⟨_,c.1⟩ ⟨y,p⟩ j).2
    exact f (((e _ (membership.mpr ⟨_,h,_,k,rfl⟩) ne).mp ⟨c.1,p⟩).1)
  rintro (⟨s,h,q,rfl⟩|⟨v,h,q,rfl⟩)
  · exact liftLeft b h q
  exact liftRight a h q

#print axioms axesOnly
end Rect
end Profiles
end Shared
