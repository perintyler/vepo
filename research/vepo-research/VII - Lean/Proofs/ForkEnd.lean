import ForkLevels
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

variable {loop : Bool} {T j : Nat}

theorem directSource (g : Setup ids x y i T) (v : a∈ids) (d : b≠i)
    (p : (a,b)∈exampleGraph ids x y i T n loop) :
    a=x ∧ loop=false := by
  rcases edge.mp p with ⟨_,t⟩|⟨j,l,h,_⟩
  · exact (d t).elim
  have := g.low _ v
  have f : a≠i := fun e => g.inv (e ▸ v)
  cases loop <;> simp [point,head] at * <;> grind

theorem direct (g : Setup ids x y i T) :
    Direct (visible ids) (expose ids (exampleGraph ids x y i T n loop)) i := by
  constructor
  · exact fun a v => ⟨v,one.mpr (edge.mpr (.inl ⟨v,rfl⟩))⟩
  intro a b u v d c _ p q
  by_cases e : c=i
  · omega
  exact (d ((directSource g u e (one.mp p.2)).1.trans
    (directSource g v e (one.mp q.2)).1.symm)).elim

theorem onlyEnd (g : Setup ids x y i T) (u : a∈ids) (v : b∈ids) (d : a≠b)
    (p : Walk (exampleGraph ids x y i T n loop) a b m) :
    b=y ∧ n+1+loop.toNat≤m := by
  have h : b=y := by
    cases p with
    | start => contradiction
    | step _ e =>
      have f : b≠i := fun t => g.inv (t ▸ v)
      have := g.low _ v
      rcases edge.mp e with ⟨_,t⟩|⟨j,l,_,p⟩
      · contradiction
      simp only [point] at p
      grind
  subst b
  exact ⟨rfl,walkLower g u d p⟩

theorem cover (g : Setup ids x y i T) :
    Covers ids (exampleGraph ids x y i T n loop) (i::List.range' T n) := by
  intro a b e m
  rcases edge.mp e with ⟨_,t⟩|⟨j,l,_,p⟩
  · simp [t]
  have h : b≠y := fun t => m (t.symm ▸ g.right)
  simp only [point] at p
  rw [List.mem_cons,List.mem_range'_1]
  grind

#print axioms direct
#print axioms onlyEnd
#print axioms cover
end ForkHorizon
end Envelope
