import RewireDAG
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
namespace Example
variable {u v : Bool}

def vis (i : Nat) := i∈[3,4]
abbrev graph (u : Bool) := row vis (arc u)
abbrev core (u : Bool) := Duel.Data.row [3,4] Atomic.trio (Atomic.star u)

theorem bounded (u : Bool) : Bound vis (graph u) 18 := by
  have v (i) (h : vis i) : i<18 := by simp [vis] at h;omega
  exact ⟨v,fun i _ _ h => ⟨h.1,(finite h.2).2 (v i h.1)⟩⟩

theorem lookup (h : vis x) : Route (arc u) x y n ↔ (y,n) ∈ paths u 5 x := by
  refine ⟨fun t => complete t ?_,sound⟩
  have v := (finite t).1
  have : height x=5 := by simp [vis] at h;unfold height;grind
  omega

theorem lookupCore (t : c∈Atomic.trio) : graph u x c n ↔ core u x c n := by
  change (vis x ∧ Route (arc u) x c n) ↔ vis x ∧ _
  apply and_congr_right
  intro h
  rw [lookup h]
  simp [Atomic.trio] at t
  simp [vis] at h
  rcases h with rfl|rfl <;> rcases t with rfl|rfl|rfl <;> cases u <;>
    simp [paths,parents,Duel.Data.restrict,Atomic.trio,Atomic.star,eq_comm]

theorem shared (p : graph u 3 c a) (q : graph u 4 c b) : c∈Atomic.trio := by
  have x := (lookup p.1).mp p.2
  have y := (lookup q.1).mp q.2
  cases u <;> simp [paths,parents,Atomic.trio] at x y ⊢ <;> grind

theorem near (u : Bool) : Near (arc u) 3 0 (if u then 2 else 3) := by
  have t (n) : Route (arc u) 3 0 n ↔ n=if u then 2 else 3 := by
    rw [lookup (by simp [vis] : vis 3)]
    cases u <;> simp [paths,parents]
  exact ⟨(t _).mpr rfl,fun k p => Nat.le_of_eq ((t k).mp p).symm⟩

#print axioms lookupCore
#print axioms shared
end Example
end Rewire
end Envelope
