import LeastPool
namespace Envelope
namespace HistoryLeast
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver

variable {f : Word → Nat}

theorem minBound (p : S.minOn? f=some v) (t : u∈S) : f v≤f u := by
  have a := List.apply_get_minOn?_le_of_mem (f:=f) t
  simpa [p] using a

theorem noMin : S.minOn? f=none ↔ ∀ u, u∉S := by
  constructor
  · intro p u t
    have a := List.isSome_minOn?_of_mem (f:=f) t
    simp [p] at a
  intro h
  rw [List.eq_nil_iff_forall_not_mem.mpr h,List.minOn?_nil]

def narrowest (T S : List Word) := (gaps T S).minOn? width

theorem unrestricted : narrowest T S=none ↔ Implies (listed T) (listed S) := by
  rw [narrowest,noMin]
  constructor
  · intro h
    apply Classical.byContradiction
    intro z
    obtain ⟨v,t⟩ := existsMiss z
    exact h _ (found t).1
  intro h u p
  have t := (gapLaw.mp p).2
  have a : Within (width u) (listed T) (listed S) := fun I H G B _ => h I H G B
  exact t.2 (exactLaw.mp a u t.1)

theorem threshold (p : narrowest T S=some v) (k : Nat) :
    Within k (listed T) (listed S) ↔ k<width v := by
  have t := (gapLaw.mp (List.minOn?_mem p)).2
  rw [bySize]
  refine ⟨fun a => a v t,?_⟩
  intro l w h
  have r := minBound p (found h).1
  rw [(found h).2.1] at r
  exact Nat.lt_of_lt_of_le l r

#print axioms minBound
#print axioms noMin
#print axioms unrestricted
#print axioms threshold
end HistoryLeast
end Envelope
