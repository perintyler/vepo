import ForkChain
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

variable {loop : Bool} {T j : Nat}

def level (y i T n bias terminal a : Nat) :=
  if a=i then terminal else if a=y then n+1+bias else
    if T≤a then a-T+1+bias else 0

theorem phases (g : Setup ids x y i T) (h : loop=true → c=1) (t : j≤n+1) :
    level y i T n loop.toNat c (point (head loop x i) y T n j)=j+loop.toNat := by
  have a := g.low _ g.left
  have b := g.low _ g.right
  have e := g.lt
  have d := g.diff
  have f : x≠i := fun l => g.inv (l ▸ g.left)
  have r : y≠i := fun l => g.inv (l ▸ g.right)
  cases loop <;> simp [point,head,level] at * <;> grind

theorem levelStep (g : Setup ids x y i T) (p : (a,b)∈exampleGraph ids x y i T n loop) :
    level y i T n loop.toNat loop.toNat b ≤ level y i T n loop.toNat loop.toNat a + 1 := by
  rcases edge.mp p with ⟨_,rfl⟩|⟨j,l,rfl,rfl⟩
  · cases loop <;> simp [level]
  rw [phases g (by intro t;rw [t];rfl) (by omega),phases g (by intro t;rw [t];rfl) (by omega)]
  omega

theorem walkLower (g : Setup ids x y i T) (u : z∈ids) (d : z≠y)
    (p : Walk (exampleGraph ids x y i T n loop) z y m) : n+1+loop.toNat≤m := by
  have h : ∀ a m, Walk (exampleGraph ids x y i T n loop) z a m →
      level y i T n loop.toNat loop.toNat a≤m := by
    intro a m w
    induction w with
    | start =>
      have f : z≠i := fun t => g.inv (t ▸ u)
      simp [level,f,d,Nat.not_le_of_lt (g.low z u)]
    | step _ e ih => exact Nat.le_trans (levelStep g e) (Nat.succ_le_succ ih)
  have r : y≠i := fun l => g.inv (l ▸ g.right)
  simpa [level,r] using h _ _ p

theorem acyclic (g : Setup ids x y i T) :
    Acyclic (exampleGraph ids x y i T n false) := by
  let rank := level y i T n false.toNat (n+2)
  have step : ∀ a b, (a,b)∈exampleGraph ids x y i T n false → rank a < rank b := by
    intro a b m
    unfold rank
    rcases edge.mp m with ⟨v,e⟩|⟨j,l,rfl,rfl⟩
    · subst b
      have d : a≠i := fun f => g.inv (f ▸ v)
      simp [level,d,Nat.not_le_of_lt (g.low _ v)]
      split <;> omega
    rw [phases g (by simp) (by omega),phases g (by simp) (by omega)]
    omega
  intro a m w
  have f : ∀ b n', Walk (exampleGraph ids x y i T n false) a b n' → rank a+n'≤rank b := by
    intro b l p
    induction p with
    | start => exact Nat.le_refl _
    | step _ e ih => have := step _ _ e;omega
  have := f _ _ w
  omega

#print axioms walkLower
#print axioms acyclic
end ForkHorizon
end Envelope
