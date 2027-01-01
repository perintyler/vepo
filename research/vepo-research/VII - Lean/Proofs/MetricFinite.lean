import MetricRise
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
open Edits
variable {V A C : Winners.Table} {k : Nat} {ds : List Cell}
variable {r : Nat}

def clip (r : Nat) : Option Nat → Option Nat → Option Nat
  | some m,some n => some (max m (min n r))
  | _,_ => none

def level (T U : Winners.Table) (r : Nat) : Winners.Table :=
  fun i j => clip r (T i j) (U i j)

theorem betweenClip {a b : Option Nat} (h : Later a b) (r : Nat) :
    Later a (clip r a b) ∧ Later (clip r a b) b := by
  cases a <;> cases b <;> simp [clip,Later] at * <;> omega

theorem recover {a b : Option Nat} (h : clip r a b=some n) :
    ∃ x y, a=some x ∧ b=some y ∧ n=max x (min y r) := by
  cases a <;> cases b <;> simp [clip] at * <;> omega

theorem limited (h : Rise ids B T U)
    (v : Mix ids B (level T U r) (level T U (r+1)) V) : Fits ids B T V := by
  apply fit h
  · intro i p j q
    rcases v i p j q with e|e <;> rw [e] <;> exact betweenClip (h.slower _ p _ q) _
  intro i p j q ne k z d n a b
  have dp : d≠0 := fun e => ne (h.start.zero i p j (h.start.inside j q) (e ▸ a))
  have u : ∃ l, r≤l ∧ clip l (T j k) (U j k)=some n := by
    rcases v j q k z with e|e
    · exact ⟨r,by omega,e.symm.trans b⟩
    exact ⟨r+1,by omega,e.symm.trans b⟩
  obtain ⟨l,o,t⟩ := u
  obtain ⟨x,y,s,m,e⟩ := recover t
  obtain ⟨i0,j0,p0⟩ := h.start.tri i p j q k z d x a s
  obtain ⟨i1,j1,p1⟩ := h.stop.tri i p j q k z d y ((h.visibleEq i p j q).symm.trans a) m
  rcases v i p k z with w|w <;> rw [w] <;> simp [level,j0,j1,clip] <;> omega

theorem climbFinite (h : Rise ids B T U) (l : Limit ids B L U) :
    Series ids B (Metric ids B) (level T U 0) U := by
  have path (r) : Series ids B (Metric ids B) (level T U 0) (level T U (r+1)) := by
    induction r with
    | zero => exact connectMix (fun _ => limited h)
    | succ r ih => exact .join ih (connectMix (fun _ => limited h))
  refine .join (path L) (.rest (validEnds (path L)).2 h.stop ?_)
  rintro ⟨i,j⟩ ⟨a,b⟩
  have z := List.mem_range.mp b
  change clip _ (T i j) (U i j)=U i j
  cases e : U i j with
  | none => cases T i j <;> rfl
  | some d =>
    have := l i j d ⟨a,z,e⟩
    obtain ⟨k,g,s⟩ := h.slower i a j z d e
    simp [g,clip];omega

#print axioms climbFinite
end Geometry
end Rewire
end Envelope
