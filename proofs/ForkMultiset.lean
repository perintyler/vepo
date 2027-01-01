import ForkSharp
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

variable {loop : Bool} {T j : Nat}

theorem permute {v : Word} (e : w.Perm v) (s : Sum H w c m) : Sum H v c m := by
  induction e generalizing m with
  | nil => exact s
  | cons _ _ ih =>
    obtain ⟨_,_,t,p,rfl⟩ := s
    exact ⟨_,_,t,ih p,rfl⟩
  | swap =>
    obtain ⟨_,_,t,⟨_,_,u,p,rfl⟩,rfl⟩ := s
    exact ⟨_,_,u,⟨_,_,t,p,rfl⟩,by omega⟩
  | trans _ _ h g => exact g (h s)

theorem rest (r : UnitRows I H) (s : Sum H w y 0) :
    w=List.replicate w.length y := by
  induction w with
  | nil => rfl
  | cons a w ih =>
    obtain ⟨m,n,t,p,h⟩ := s
    have d := r.zero _ _ (show H a y 0 by rwa [show m=0 by omega] at t)
    rw [List.length_cons,List.replicate_succ]
    rw [d]
    exact congrArg (List.cons y) (ih (by rwa [show n=0 by omega] at p))

theorem fixedSource (g : Setup ids x y i T) (v : a∈ids) (u : a≠x)
    (p : Walk (exampleGraph ids x y i T n false) a c m) : c=a ∨ c=i := by
  induction p with
  | start => exact .inl rfl
  | @step b c m _ e ih =>
    by_cases h : c=i
    · exact .inr h
    rcases ih with f|f
    · subst b
      exact (u (directSource g v h e).1).elim
    rcases edge.mp e with ⟨_,b⟩|⟨j,l,o,_⟩
    · contradiction
    have d : x≠i := fun t => g.inv (t ▸ g.left)
    have := g.lt
    simp only [point,head] at o
    grind

theorem special (g : Setup ids x y i T) (v : a∈ids) (u : a≠y)
    (p : Walk (exampleGraph ids x y i T n false) a y m) :
    a=x ∧ n+1≤m := by
  refine ⟨?_,walkLower g v u p⟩
  by_cases d : a=x
  · exact d
  rcases fixedSource g v d p with h|h
  · exact (u h.symm).elim
  exact (g.inv (h ▸ g.right)).elim

theorem single (g : Setup ids x y i T)
    (p : Sum (expose ids (exampleGraph ids x y i T n false)) w y m)
    (a : x∈w) (b : m≤n+1) : w.Perm (ForkClass.probe x y w.length) := by
  have l := List.perm_cons_erase a
  obtain ⟨j,k,h,q,e⟩ := permute l p
  have z := (special g h.1 g.diff h.2).2
  have u := rest unit (show Sum (expose ids (exampleGraph ids x y i T n false))
      (w.erase x) y 0 by rwa [show k=0 by omega] at q)
  exact l.trans (by rw [ForkClass.probe,u,List.length_erase_of_mem a])

#print axioms permute
#print axioms single
end ForkHorizon
end Envelope
