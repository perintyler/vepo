import TagRight
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

abbrev original (ms : Word) (d : Nat) := explain ms d d d

def fit (R : X → Nat → Nat → Prop) (x : X) (d p q r : Nat) (l m : Word) :=
  ∃ a b f, a≤1 ∧ b≤1 ∧ f≤1 ∧ Below l (front p q a b) ∧ Below m (back r f) ∧
    tag R x d f (f+(d-1)) (a+b)

theorem fitSize (h : fit R x d p q r l m) :
    l.length=2*p+2*q+4 ∧ m.length=2*r+2 := by
  obtain ⟨a,b,f,y,z,u,v,t,_⟩ := h
  exact ⟨(belowSize v).trans (frontSize y z),(belowSize t).trans (backSize u)⟩

theorem cut (t : 4≤d) (h : Emits (query ms d p q r) d w) :
    ∃ l v m, w=l++v++m ∧ fit (original ms d) (old v) d p q r l m := by
  obtain ⟨s,j,y,z,e,rfl,h₁,h₂⟩ := splitLaw.mp h
  obtain ⟨i,k,u,v,rfl,rfl,g,o⟩ := splitLaw.mp h₁
  obtain ⟨a,b,l,ha,hb,lo,hi,x,rfl⟩ := (leftLaw t).mp g
  obtain ⟨f,m,hf,low,up,y,rfl⟩ := (rightLaw (by omega)).mp h₂
  refine ⟨l,core d i j v,m,by simp [core],
    a,b,f,ha,hb,hf,x,y,i,j,lo,hi,low,up,k,v,e,o,?_⟩
  exact (recover t (by omega) (by omega)).symm

theorem paste (t : 4≤d) (h : fit (original ms d) (old v) d p q r l m) :
    Emits (query ms d p q r) d (l++v++m) := by
  obtain ⟨a,b,f,ha,hb,hf,x,y,i,j,lo,hi,low,up,k,z,e,o,s⟩ := h
  have g : Emits (left d p q) i (l++pad (2*d-i-4)) :=
    (leftLaw t).mpr ⟨_,_,_,ha,hb,lo,hi,x,rfl⟩
  have h : Emits (right d r) j (pad (2*d-j-2)++m) :=
    (rightLaw (by omega)).mpr ⟨_,_,hf,low,up,y,rfl⟩
  have z' : core d i j z=v := oldInj ((recover t (by omega) (by omega)).trans s)
  rw [←z']
  have z := join (join g o) h
  rw [e] at z
  simpa [query,core] using z

#print axioms cut
#print axioms paste
end Tags
end EndTrim
