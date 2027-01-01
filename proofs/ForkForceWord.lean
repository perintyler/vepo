import ForkMultiset
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

variable {loop : Bool} {T j : Nat}

def calibrated (i y n k : Nat) := n+1+(if i≤y then 1 else 0)=k

theorem hiddenSafe (r : UnitRows I H) (v : Direct I H i) (o : Over I w) (p : Mixed w)
    (d : ¬I c) (s : Sum H w c m) : Before w.length i m c := by
  obtain ⟨u,b⟩ := ones r o d s
  rcases Nat.eq_or_lt_of_le u with f|f
  · obtain ⟨x,l,y,h,g⟩ := p
    exact .inr ⟨f,v.2 x y (o x l) (o y h) g c d (b f.symm x l) (b f.symm y h)⟩
  exact .inl f

theorem forceWord (g : Setup ids x y i T) (r : i<B) (a : calibrated i y n k)
    (l : w.length≤k)
    (p : Different (visible ids) (expose ids (exampleGraph ids x y i T n false))
      (row (visible ids) B i) w) :
    w.Perm (ForkClass.probe x y k) := by
  obtain ⟨o,t,e⟩ := p
  have z : Mixed w := by
    apply Classical.byContradiction
    intro d
    obtain ⟨j,m⟩ := List.exists_mem_of_ne_nil w (by intro f;simp [f] at t)
    exact e (equalAt (constant unit o d m) (constant rowUnit o d m))
  have v := direct (n:=n) (loop:=false) g
  apply Classical.byContradiction
  intro f
  apply e
  refine equalAt ⟨by simpa using flat (fun x h => v.1 x (o x h)),?_⟩
    (modelWins g.inv r o z)
  intro c m s
  by_cases h : visible ids c
  · obtain ⟨j,q,d⟩ := ForkClass.diff z c
    obtain ⟨b,u,_⟩ := entry s q
    have y1 := (onlyEnd g u.1 h d u.2).1
    subst c
    obtain ⟨j1,lb⟩ := special g u.1 d u.2
    subst j
    apply Classical.byContradiction
    intro bad
    unfold Before at bad
    unfold calibrated at a
    have e1 : m≤n+1 ∧ w.length=k := by split at a <;> omega
    exact f (by rw [←e1.2];exact single g s q e1.1)
  exact hiddenSafe unit v o z h s

#print axioms forceWord
end ForkHorizon
end Envelope
