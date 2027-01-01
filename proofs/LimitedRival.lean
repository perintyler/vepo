import LimitedUpper
namespace Envelope
namespace ForkLimited
open RankedFork AuditWalk ForkClass ForkHorizon
variable {ids w hs : Word} {es : Edges} {a b x y z c d i B h k m n : Nat} {tests : List Word}

variable {T : Nat}

def Occupy (w : Word) (x y : Nat) :=
  x∈w ∧ y∈w ∧ ∀ z∈w, z=x ∨ z=y

theorem tally (g : Setup ids x y i T)
    (p : Sum (expose ids (exampleGraph ids x y i T n false)) w y m) :
    (∀ z∈w, z=x ∨ z=y) ∧ w.length=w.count x + w.count y ∧
      (n+1)*w.count x≤m := by
  induction w generalizing m with
  | nil => simp
  | cons z w ih =>
    obtain ⟨j,b,⟨u,l⟩,q,rfl⟩ := p
    obtain ⟨f,e,h⟩ := ih q
    by_cases d : z=y
    · subst z
      simp [Ne.symm g.diff]
      exact ⟨f,by omega,by omega⟩
    obtain ⟨rfl,h1⟩ := special g u d l
    simp [d,Nat.mul_add]
    exact ⟨f,by omega,by omega⟩

theorem rival (g : Setup ids x y i T) (r : i<B)
    (p : Different (visible ids) (expose ids (exampleGraph ids x y i T n false))
      (row (visible ids) B i) w) :
    Occupy w x y ∧ ¬Before w.length i ((n+1)*w.count x) y ∧
    w.length=w.count x+w.count y := by
  obtain ⟨o,t,e⟩ := p
  have z : Mixed w := by
    apply Classical.byContradiction
    intro b
    obtain ⟨j,m⟩ := List.exists_mem_of_ne_nil w (by intro f;simp [f] at t)
    exact e (equalAt (constant unit o b m) (constant rowUnit o b m))
  have v := ForkHorizon.direct (n:=n) (loop:=false) g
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
    obtain ⟨a,l,b⟩ := tally g s
    obtain ⟨x1,m1,d1⟩ := ForkClass.diff z x
    have yv : y∈w := (show x1=y from (a _ m1).resolve_left d1) ▸ m1
    have xv : x∈w := (show j=x from (a _ q).resolve_right d) ▸ q
    apply Classical.byContradiction
    intro bad
    exact f ⟨⟨xv,yv,a⟩,by unfold Before at *;omega,l⟩
  exact hiddenSafe unit v o z h s

#print axioms tally
#print axioms rival
end ForkLimited
end Envelope
