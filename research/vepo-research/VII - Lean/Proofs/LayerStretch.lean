import LayerRadius
namespace Envelope
namespace WalkLayers
open AuditWalk
variable {es gs lo hi : Edges} {ids w : Word} {x y z n m k c : Nat} {ds : Sheet}

def line (es : Edges) (x : Nat) := x::core es x
def grade (es : Edges) (x y : Nat) := (line es x).idxOf y

def stretch (es : Edges) (x : Nat) : Edges :=
  (sources es).flatMap fun i =>
    ((destinations es).filter fun j => decide (grade es x j ≤ grade es x i + 1)).map (i,·)

theorem link : (y,z)∈stretch es x ↔
    y∈sources es ∧ z∈destinations es ∧ grade es x z ≤ grade es x y + 1 := by
  simp [stretch]

theorem ranked (p : Walk (stretch es x) x y n) : grade es x y≤n := by
  induction p with
  | start => simp [grade,line]
  | step _ e ih =>
    have := (link.mp e).2.2
    omega

theorem point (h : x∈sources es) (b : n≤(core es x).length) :
    ∃ y, y∈sources es ∧ grade es x y=n ∧ Walk (stretch es x) x y n := by
  induction n with
  | zero => exact ⟨x,h,by simp [grade,line],.start⟩
  | succ n ih =>
    obtain ⟨y,t,e,p⟩ := ih (by omega)
    let z := (core es x)[n]
    have m := internal.mp (show z∈core es x from List.getElem_mem _)
    have u : (line es x).Nodup :=
      List.nodup_cons.mpr ⟨by simp [internal],Arms.distinct _⟩
    have v : grade es x z=n+1 := u.idxOf_getElem (n+1) (by simp [line];omega)
    exact ⟨z,m.2.2,v,.step p (link.mpr ⟨t,m.1,by omega⟩)⟩

theorem lowHead (h : x∈sources es) :
    ∃ z, z∈destinations es ∧ grade es x z≤1 := by
  by_cases b : (core es x).length=0
  · obtain ⟨⟨_,z⟩,u,rfl⟩ := List.mem_map.mp h
    refine ⟨z,List.mem_map.mpr ⟨_,u,rfl⟩,?_⟩
    exact Nat.le_trans List.idxOf_le_length (by simp [line,b])
  obtain ⟨z,_,e,p⟩ := point h (show 1≤(core es x).length by omega)
  cases p with
  | step _ u => exact ⟨z,(link.mp u).2.1,Nat.le_of_eq e⟩

#print axioms ranked
#print axioms point
end WalkLayers
end Envelope
