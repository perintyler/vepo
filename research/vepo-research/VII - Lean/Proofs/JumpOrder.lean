import JumpConflict
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

namespace Jump
variable {r : Request} {p : Nat → Bool}

def free (r : Request) : Nat → Nat → Bool
  | 0,_ => false
  | n+1,j => decide (j<r.bound) && need r j (free r n)

theorem freeLaw (v : Valid r) : free r (n+1) j=true ↔
    j<r.bound ∧ Need r j (fun x => free r n x=true) := by
  rw [free,Bool.and_eq_true,decide_eq_true_eq,needLaw v]

theorem persist (v : Valid r) (a : free r n j=true) (l : n≤k) : free r k j=true := by
  induction n generalizing k j with
  | zero => simp [free] at a
  | succ n ih =>
    cases k with
    | zero => omega
    | succ k =>
      obtain ⟨g,h⟩ := (freeLaw v).mp a
      exact (freeLaw v).mpr ⟨g,mono h fun _ t => ih t (by omega)⟩

theorem release (a : Pair r E) (g : DAG (union E (H r))) (l : j<r.bound)
    (q : height r.bound (union E (H r)) j≤n) : free r n j=true := by
  classical
  induction n generalizing j with
  | zero =>
    have m : j∈(List.range r.bound).filter
        (fun x => decide (Reaches (union E (H r)) x j)) :=
      List.mem_filter.mpr ⟨List.mem_range.mpr l,decide_eq_true ⟨_,.self _⟩⟩
    have t := List.length_pos_of_mem m
    unfold height at q
    omega
  | succ n ih =>
    refine (freeLaw (required a).1).mpr ⟨l,mono ((required a).2.2 j l) ?_⟩
    intro x e
    have t := earlier a.2.1.1 g e
    exact ih (a.2.1.1.2 x j e).1 (by omega)

def before (r : Request) : Graph := fun x y =>
  ∃ t<r.bound, free r t x=true ∧ free r t y=false

theorem supports (v : Valid r) (f : ∀ j<r.bound, free r r.bound j=true) :
    ∀ j<r.bound, Need r j (fun x => before r x j) := by
  intro j l
  obtain ⟨n,u,a⟩ := least (p:=fun k => free r k j=true) ⟨_,f j l⟩
  cases n with
  | zero => simp [free] at u
  | succ n =>
    exact mono ((freeLaw v).mp u).2 (fun _ e => ⟨n,a _ (f j l),e,
      Bool.eq_false_iff.mpr fun t => Nat.not_succ_le_self n (a _ t)⟩)

theorem order (v : Valid r) : DAG (before r) := by
  have aux {i j n} (t : Route (before r) i j n) (k) (e : free r k j=true) :
      ∃ d, free r d i=true ∧ d+n≤k := by
    induction t generalizing k with
    | self => exact ⟨_,e,by omega⟩
    | step a _ ih =>
      obtain ⟨d,g,l⟩ := ih _ e
      obtain ⟨u,_,s,h⟩ := a
      have t : ¬d≤u := fun z => by have := persist v g z; simp [h] at this
      exact ⟨u,s,by omega⟩
  intro i n t
  cases n with
  | zero => rfl
  | succ n =>
    have a : ∃ k, free r k i=true := by
      cases t with
      | step e _ => obtain ⟨k,_,w,_⟩ := e; exact ⟨k,w⟩
    obtain ⟨_,u,b⟩ := least a
    obtain ⟨d,q,h⟩ := aux t _ u
    have := b d q
    omega

#print axioms release
#print axioms supports
#print axioms order
end Jump
end Fixed
end Geometry
end Rewire
end Envelope
