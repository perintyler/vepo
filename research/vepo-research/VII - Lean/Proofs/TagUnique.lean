import TagCut
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

def body (w : Word) := (w.drop 4).take (w.length-6)

theorem bodyLaw (v : Word) : body (old v)=v := by
  rw [body,old,List.append_assoc,List.drop_left' (by rfl : (pad 4).length=4)]
  exact List.take_left' (by simp [pad])

theorem originalCut (t : 4≤d) (e : original ms d w i j) :
    old (body w)=w ∧ w∈outputs ms d d d := by
  have e' := e
  obtain ⟨k,v,s,u,rfl⟩ := e
  refine ⟨?_,textLaw.mpr (padded.mpr ⟨i,j,by omega,by omega,e'⟩)⟩
  rw [← recover t (by omega) (by omega),bodyLaw]

theorem fitCut (t : 4≤d) (e : fit (original ms d) w d p q r l m) :
    old (body w)=w ∧ w∈outputs ms d d d := by
  obtain ⟨_,_,_,_,_,_,_,_,i,j,_,_,_,_,h⟩ := e
  exact originalCut t h

theorem slices {l' m' v' : Word} (h : l++v++m=l'++v'++m')
    (s : l.length=l'.length) (t : m.length=m'.length) : l=l' ∧ v=v' ∧ m=m' := by
  have y := congrArg List.length h
  simp only [List.length_append] at y
  have z : (l++v).length=(l'++v').length := by simp only [List.length_append];omega
  have e := List.append_inj_left h z
  exact ⟨List.append_inj_left e s,List.append_inj_right e s,List.append_inj_right h z⟩

theorem uniqueOutput {l' m' : Word} (t : 4≤d)
    (x : fit (original ms d) u d p q r l m) (y : fit (original ms d) v d p q r l' m')
    (e : l++body u++m=l'++body v++m') : u=v ∧ l=l' ∧ m=m' := by
  obtain ⟨rfl,h,rfl⟩ := slices e ((fitSize x).1.trans (fitSize y).1.symm)
    ((fitSize x).2.trans (fitSize y).2.symm)
  exact ⟨(fitCut t x).1.symm.trans ((congrArg old h).trans (fitCut t y).1),rfl,rfl⟩

#print axioms uniqueOutput
end Tags
end EndTrim
