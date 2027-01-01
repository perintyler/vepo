import ForkPanelPrice
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

def project : Word → Word
  | [] => []
  | x::xs => [x,(xs.find? (· != x)).getD x]

theorem projection (a : Mixed w) : ∃ x∈w, ∃ y∈w, x≠y ∧ project w=[x,y] := by
  cases w with
  | nil => simp [Mixed] at a
  | cons x xs =>
    obtain ⟨y,b,d⟩ := ForkClass.diff a x
    have e : y∈xs := (List.mem_cons.mp b).resolve_left d
    cases f : xs.find? (· != x) with
    | none =>
      have := List.find?_eq_none.mp f _ e
      simp [d] at this
    | some z =>
      have t := List.mem_of_find?_eq_some f
      have h : z≠x := by simpa using List.find?_some f
      exact ⟨x,List.mem_cons_self,z,List.mem_cons_of_mem _ t,Ne.symm h,by simp [project,f]⟩

theorem lone (p : Walk [(x,y)] a c m) : c=a ∨ a=x ∧ c=y := by
  induction p with
  | start => exact .inl rfl
  | step _ e ih =>
    simp at e
    grind

theorem dagEdge (d : x≠y) : Acyclic [(x,y)] := by
  intro a n p
  cases p with
  | start => rfl
  | step u e =>
    have h := lone u
    simp at e
    grind

theorem shared (d : x≠y) (e : a≠b) (p : Walk [(x,y)] a c m)
    (q : Walk [(x,y)] b c n) : [a,b].Perm [x,y] := by
  have h := lone p
  have g := lone q
  have : (a=x ∧ b=y) ∨ (a=y ∧ b=x) := by grind
  rcases this with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
  · exact .refl _
  exact .swap _ _ _

theorem collapsed (d : x≠y) (p : Different (visible ids) (expose ids [(x,y)])
    (row (visible ids) B B) w) : (project w).Perm [x,y] := by
  obtain ⟨o,l,e⟩ := p
  have z : Mixed w := by
    apply Classical.byContradiction
    intro b
    obtain ⟨a,m⟩ := List.exists_mem_of_ne_nil w (by intro f;simp [f] at l)
    exact e (equalAt (constant unit o b m) (constant rowUnit o b m))
  obtain ⟨a,h,b,g,t,f⟩ := projection z
  rw [f]
  apply Classical.byContradiction
  intro k
  apply e
  intro c n
  constructor
  · intro u
    obtain ⟨_,⟨_,p⟩,_⟩ := entry u.1 h
    obtain ⟨_,⟨_,q⟩,_⟩ := entry u.1 g
    exact (k (shared d t p q)).elim
  exact fun u => (missing empty o z u.1).elim

#print axioms collapsed
end ForkHorizon
end Envelope
