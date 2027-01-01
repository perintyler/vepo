import HistoryForecast
namespace Refinement
open Occupancy.Batch
variable {X K G : Type} {f : X → K} {g : X → G} {xs : List X} {bs : List (List X)}

open Shared

theorem keyLaw (F : Family X) (rows : List (Mask X)) (s : Mask X) (b : Nat) :
    occupancy (rows.map (pair (Key F) (Sub s))) (b+2)=
      occupancy (rows.map (Key F)) (b+2) ↔ Shared.Safe (fun v => v∈rows) F s := by
  rw [unchanged]
  constructor
  · exact fun h x y l u e => Iff.of_eq (h x l y u (complete.mp e))
  · exact fun h x l y u e => propext (h x y l u (complete.mpr e))

theorem hullLaw (F : Family X) (rows : List (Mask X)) (s : Mask X) (b : Nat)
    (p : hull (fun v => v∈rows) s∈rows)
    (q : hull (fun v => v∈rows) (Key F (hull (fun v => v∈rows) s))∈rows) :
    occupancy (rows.map (pair (Key F) (Sub s))) (b+2)=
      occupancy (rows.map (Key F)) (b+2) ↔ criterion (fun v => v∈rows) F s :=
  (keyLaw F rows s b).trans (test (R:=fun v => v∈rows) p q)
#print axioms hullLaw
end Refinement
