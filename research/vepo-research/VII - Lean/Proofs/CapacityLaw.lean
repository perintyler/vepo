import Attainment
import Uniform
namespace Groups

theorem capacityLaw {t i g} : Pack t (i+1) g 0 ↔ g ≤ u t i :=
  ⟨uniform,plain (attainable t)⟩

namespace Footprints
open Shared Receipts Receipts.Policy
variable {G X : Type}

theorem calls {groups : List G} {items : List X} {i : Nat} (a : groups.Nodup)
    (b : items.Nodup) (two : ∀ x : X, ∃ y, y ≠ x)
    (m : 1 < groups.length * items.length) (size : items.length=i+1) (t : Nat) :
    (∃ tree : Tree (G × X) (t+1), Exact (withNone (family groups items)) id tree) ↔
      groups.length ≤ u t i := by
  rw [exactCost a b two m, size, capacityLaw]

set_option maxHeartbeats 2000000 in
theorem frontier : u 163 127 < 2^121 ∧ 2^121 ≤ u 164 127 := by decide +kernel

theorem large {groups : List G} {items : List X}
    (a : groups.Nodup) (b : items.Nodup) (g : groups.length=2^121) (k : items.length=128)
    (two : ∀ x : X, ∃ y, y ≠ x) (t : Nat) :
    (∃ tree : Tree (G × X) (t+1), Exact (withNone (family groups items)) id tree) ↔
      165 ≤ t+1 := by
  rw [calls (i:=127) a b two (by rw [g,k]; decide) k,g]
  constructor
  · intro fit
    by_cases d : t≤163
    · have e := Nat.le_trans fit (taller d 127)
      have := frontier.1
      omega
    omega
  · intro d
    exact Nat.le_trans frontier.2 (taller (by omega) _)

#print axioms frontier
#print axioms large
#print axioms calls
end Footprints
#print axioms capacityLaw
end Groups
