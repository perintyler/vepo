import EndPad
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

def explain (ms : List Bool) (a b d : Nat) (w : Word) (i j : Nat) :=
  ∃ k v, i+k+j=d ∧ Emits ms k v ∧ pad (2*a-i) ++ v ++ pad (2*b-j)=w

theorem padded : Emits (pad a++ms++pad b) d w ↔ Feasible (explain ms a b d) a b w := by
  rw [splitLaw]
  constructor
  · rintro ⟨s,j,u,v,rfl,rfl,h,z⟩
    obtain ⟨i,k,y,t,rfl,rfl,l,g⟩ := splitLaw.mp h
    obtain ⟨m,rfl⟩ := zeroLaw.mp l
    obtain ⟨n,rfl⟩ := zeroLaw.mp z
    exact ⟨i,j,m,n,k,t,rfl,g,rfl⟩
  rintro ⟨i,j,m,n,k,t,rfl,g,rfl⟩
  exact ⟨i+k,j,_,_,rfl,rfl,join (zeroLaw.mpr ⟨m,rfl⟩) g,zeroLaw.mpr ⟨n,rfl⟩⟩

def restore (a b l r : Nat) (v : Word) :=
  pad (2*(a-l)) ++ v ++ pad (2*(b-r))

theorem restoreInj {l r : Nat} (e : restore a b l r u=restore a b l r v) : u=v := by
  simpa [restore] using e

theorem putBack {l r : Nat} (m : l≤a) (n : r≤b) (u : i≤l) (t : j≤r) (v : Word) :
    restore a b l r (pad (2*l-i) ++ v ++ pad (2*r-j))=pad (2*a-i) ++ v ++ pad (2*b-j) := by
  rw [restore,← List.append_assoc,← List.append_assoc,padPlus,List.append_assoc,padPlus,
    show 2*(a-l)+(2*l-i)=2*a-i by omega,show 2*r-j+2*(b-r)=2*b-j by omega]

theorem trimLaw {l r : Nat} (m : l≤a) (n : r≤b) :
    Feasible (explain ms a b d) l r w ↔
    ∃ v, Emits (pad l++ms++pad r) d v ∧ restore a b l r v=w := by
  constructor
  · rintro ⟨i,j,u,t,k,v,e,h,rfl⟩
    exact ⟨_,padded.mpr ⟨i,j,u,t,k,v,e,h,rfl⟩,putBack m n u t _⟩
  rintro ⟨v,h,rfl⟩
  obtain ⟨i,j,u,t,k,v,e,g,rfl⟩ := padded.mp h
  exact ⟨i,j,u,t,k,v,e,g,(putBack m n u t _).symm⟩

#print axioms trimLaw
end EndTrim
