import MetricFinite
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
open Edits
variable {V A C : Winners.Table} {k : Nat} {ds : List Cell}

def rank (ids : Word) (T : Winners.Table) (i : Nat) :=
  (ids.filter fun j => (T i j).isSome).length

theorem rankDrops (h : Metric ids B T) (a : i∈ids) (b : j∈ids) (e : i≠j)
    (p : T i j=some d) (s : ¬Tied ids T i) :
    rank ids T j < rank ids T i := by
  have g (x) (q : x∈ids) (r : (T j x).isSome=true) : (T i x).isSome=true := by
    obtain ⟨_,t⟩ := Option.isSome_iff_exists.mp r
    obtain ⟨_,f,_⟩ := h.tri _ a _ b _ (h.inside x q) _ _ p t
    exact Option.isSome_iff_exists.mpr ⟨_,f⟩
  have eq : (ids.filter fun x => (T i x).isSome).filter (fun x => (T j x).isSome) =
      ids.filter (fun x => (T j x).isSome) := by
    rw [List.filter_filter]
    apply List.filter_congr
    intro x m
    apply Bool.eq_iff_iff.mpr
    simpa using (and_iff_right_of_imp (g x m))
  unfold rank
  rw [← eq]
  refine List.length_filter_lt_length_iff_exists.mpr ⟨i,?_,?_⟩
  · simp [a,h.self i a]
  exact fun r => s ⟨j,b,e,by simp [p],r⟩

def prune (ids : Word) (T U : Winners.Table) (r : Nat) : Winners.Table :=
  fun i j => if rank ids T i < r ∧ U i j=none then none else T i j

theorem deletion (h : Rise ids B T U) (r : Nat)
    (v : Mix ids B (prune ids T U r) (prune ids T U (r+1)) V) :
    Fits ids B T V := by
  have old (i) (a : i∈ids) (k) (b : k<B) :
      V i k=T i k ∨ (V i k=none ∧ U i k=none ∧ rank ids T i≤r) := by
    rcases v i a k b with e|e <;> rw [e] <;> unfold prune <;> split <;> grind
  apply fit h
  · intro i a k b
    rcases old i a k b with e|⟨e,f,_⟩
    · rw [e];exact ⟨laterSelf _,h.slower i a k b⟩
    rw [e,f];simp [Later]
  intro i p j q ne k z d n a b
  have m : T j k=some n := by
    rcases old j q k z with e|⟨e,_⟩ <;> grind
  obtain ⟨u,l,t⟩ := h.start.tri i p j q k z d n a m
  rcases old i p k z with e|⟨_,e,g⟩
  · exact ⟨_,e.trans l,t⟩
  have s : ¬Tied ids T i := by
    intro w
    have := h.shared i p w k z
    simp [l,e] at this
  have lt := rankDrops h.start p q ne a s
  have f : U j k=none := by
    cases w : U j k with
    | none => rfl
    | some y =>
      obtain ⟨_,r,_⟩ := h.stop.tri i p j q k z d y ((h.visibleEq i p j q).symm.trans a) w
      grind
  rcases v j q k z with w|w <;> simp [prune,f,show rank ids T j<r by omega,
    show rank ids T j<r+1 by omega,b] at w

#print axioms deletion
end Geometry
end Rewire
end Envelope
