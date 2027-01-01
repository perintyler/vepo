import MaskBoundary
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {ms : List (Feature S)}

theorem marginal :
    rank (pack ((a,fs)::bs))=rank (pack bs) ↔ given bs a fs := by
  rw [nested (holds (fun _ m => List.mem_cons_of_mem _ m)),perGroup]
  constructor
  · exact fun h => h (a,fs) (by simp)
  intro g b m
  rcases List.mem_cons.mp m with rfl|n
  · exact g
  exact perGroup.mp (self (pack bs)) b n

theorem sufficientMasks (h : (∀ f∈fs, ∀ x, f x=0) ∨ Span (eligible bs fs) a) :
    given bs a fs := by
  rcases h with v|p
  · intro f m
    rw [show tensor a f=(fun _ => 0) by funext z;simp [tensor,v f m,Rat.mul_zero]]
    exact .zero
  exact includeEligible p

theorem universalPrice :
    (∀ bs : List (Block X S), masks bs=ms → unital bs →
      ∀ a fs, rank (pack ((a,fs)::bs))=rank (pack bs) ↔
        (∀ f∈fs, ∀ x, f x=0) ∨ Span (eligible bs fs) a) ↔
      tiny X ∨ clearMasks ms := by
  rw [← boundary]
  constructor
  · exact fun h bs w u a fs g => (h bs w u a fs).mp (marginal.mpr g)
  exact fun h bs w u a fs => marginal.trans ⟨h bs w u a fs,sufficientMasks⟩

#print axioms universalPrice
end Schedule
end Shared
