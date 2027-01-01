import LimitedShape
namespace Envelope
namespace ForkLimited
open RankedFork AuditWalk ForkClass ForkHorizon
variable {ids w hs : Word} {es : Edges} {a b x y z c d i B h k m n : Nat} {tests : List Word}

def Passes (ids : Word) (es : Edges) (i h k : Nat) :=
  ∀ x∈ids, ∀ y∈ids, x≠y →
    Best (expose ids es) (ask x y (span i h k x y)) i (span i h k x y)

theorem passed (t : 2≤k) (v : i∉ids) (r : i<B)
    (f : ∀ w∈schedule ids i h k, Exact (expose ids es) (row (visible ids) B i) w) :
    Passes ids es i h k := by
  intro x u y b d
  obtain ⟨w,p,q⟩ := selected (i:=i) (h:=h) t u b d
  have l := (spans (i:=i) (h:=h) (a:=x) (b:=y) t).1
  have a := modelWins (I:=visible ids) v r (ports l u b) (both l d)
  rw [size l] at a
  exact (exactPerm q (f _ p) _ _).mpr a

theorem stepOne (m : Many (visible ids)) (t : 2≤k) (v : i∉ids)
    (f : Passes ids es i h k) : Direct (visible ids) (expose ids es) i := by
  constructor
  · intro x u
    obtain ⟨y,b,d⟩ := RankedFork.other m x
    have l := (spans (i:=i) (h:=h) (a:=x) (b:=y) t).1
    exact (ones unit (ports l u b) v (f x u y b d).1).2 (size l).symm x List.mem_cons_self
  intro x y u b d c _ a z
  have l := (spans (i:=i) (h:=h) (a:=x) (b:=y) t).1
  have e : ∀ j∈ask x y (span i h k x y), expose ids es j c 1 := by
    intro j p
    rcases (supports l).mp p with rfl|rfl <;> assumption
  have s := (f x u y b d).2 _ _ (flat e)
  rw [ask,size l,Nat.mul_one] at s
  unfold Before at s
  omega

theorem blocked (f : Passes ids es i h k) (u : x∈ids) (b : y∈ids)
    (d : x≠y) (p : Walk es x y n) : Before (span i h k x y) i n y :=
  (f x u y b d).2 y n ⟨n,0,⟨u,p⟩,repeated unit b _,rfl⟩

#print axioms stepOne
#print axioms blocked
end ForkLimited
end Envelope
