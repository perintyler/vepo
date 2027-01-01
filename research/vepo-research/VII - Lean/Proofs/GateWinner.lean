import GateCosts
namespace Envelope
namespace ForkGate
open RankedFork AuditWalk Leaves ForkClass
variable {ids w u v : Word} {es : Edges} {I : Nat → Prop} {H : Row} {x y z a b c d i j k m n δ T : Nat}

theorem oldBound (h : Bound I H T) (t : 2≤w.length) (s : Sum H w c n) : c<T := by
  cases w with
  | nil => simp at t
  | cons _ _ =>
    obtain ⟨_,_,p,_⟩ := s
    exact (h.row _ _ _ p).2

theorem wins (h : Bound I H T) (o : Over I w) (t : 2≤w.length) (l : i<T) :
    Best (Path (build T δ w) H) (ports T δ w) i n ↔
      ∃ m, Best H w i m ∧ m≤w.length+δ ∧ n=m+w.length := by
  constructor
  · rintro ⟨s,p⟩
    obtain ⟨m,g,rfl⟩ := (oldCost h o l).mp s
    have z := p T _ ((rootCost h o t).mpr rfl)
    unfold Before at z
    refine ⟨m,⟨g,?_⟩,by omega,rfl⟩
    intro d k b
    have a := p d _ ((oldCost h o (oldBound h t b)).mpr ⟨_,b,rfl⟩)
    unfold Before at *
    omega
  rintro ⟨m,b,e,rfl⟩
  refine ⟨(oldCost h o l).mpr ⟨m,b.1,rfl⟩,?_⟩
  intro d k s
  rcases Nat.lt_or_ge d T with a|a
  · obtain ⟨j,g,rfl⟩ := (oldCost h o a).mp s
    have := b.2 d j g
    unfold Before at *
    omega
  have := onlyRoot h o t a s
  subst d
  have := (rootCost h o t).mp s
  unfold Before
  omega

theorem lexical (h : Bound I H T) (o : Over I w) (t : 2≤w.length) (l : i<T) :
    Picks (Path (build T 0 w) H) (ports T 0 w) i ↔ Conformance.Pass H (cut i w) := by
  have u : 2≤(ports T 0 w).length := by simpa [ports,tips]
  simp only [Picks,and_iff_right u,wins h o t l,Conformance.Pass,cut,Nat.add_zero]
  grind

open Ballot

theorem strict (h : Bound I H T) (o : Over I w) (t : 2≤w.length) (l : i<T)
    (p : Rule T i) :
    Chooses p (Path (build T 1 (w++w)) H) (ports T 1 (w++w)) ↔
      Conformance.Pass H (cut i w) := by
  have q : Over I (w++w) := fun x u => (List.mem_append.mp u).elim (o x) (o x)
  have r : 2≤(w++w).length := by simp;omega
  rw [factor l]
  constructor
  · rintro ⟨n,b,_⟩
    obtain ⟨m,g,e,_⟩ := (wins h q r l).mp b
    obtain ⟨k,a,u⟩ := halve g
    rw [List.length_append] at e
    exact ⟨k,a,show k≤w.length by omega⟩
  rintro ⟨m,b,e⟩
  change m≤w.length at e
  refine ⟨m+m+(w++w).length,(wins h q r l).mpr
    ⟨_,double b,by rw [List.length_append];omega,rfl⟩,?_⟩
  intro d u z
  have := onlyRoot h q r u z
  subst d
  have := (rootCost h q r).mp z
  rw [List.length_append] at this
  omega

#print axioms lexical
#print axioms strict
end ForkGate
end Envelope
