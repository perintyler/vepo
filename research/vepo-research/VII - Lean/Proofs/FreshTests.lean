import UniversalProbe
namespace Envelope
namespace FixedProbe

def FreshTests (I : Nat → Prop) (B K : Nat) (H G : Row) :=
  ∀ w, Over (bank I B K).fresh w → ∀ c,
    Picks (Path (bank I B K) H) w c ↔ Picks (Path (bank I B K) G) w c

variable {I : Nat → Prop} {H G : Row} {B D : Nat}

theorem complete (h : Bound I H B) (g : Bound I G B) (a : Capped I H D) (b : Capped I G D) :
    FreshTests I B (D+1) H G ↔ Trials I H G := by
  constructor
  · intro tests
    apply (equivalence h g).mpr
    apply (sufficient h g a b).mp
    exact fun _ o _ _ _ _ _ => tests _ (freshOnly o) _
  · intro tr w m c
    exact tr _ (lawful h) (apart h) (apart g) w (fun i l => .inr (m i l)) c

theorem fullTest (h : Bound I H B) (g : Bound I G B)
    (rh : UnitRows I H) (rg : UnitRows I G) (a : Capped I H D) (b : Capped I G D) :
    FreshTests I B (D+1) H G ↔ Substitutable I H G :=
  ((complete h g a b).trans (equivalence h g)).trans (full h g rh rg).symm

theorem dualTest (h : Bound I H B) (g : Bound I G B)
    (rh : UnitRows I H) (rg : UnitRows I G) (a : Capped I H D) (b : Capped I G D) :
    Responses I B D H G ∧ Original I B D H G ↔ Substitutable I H G :=
  (sharpBank h g a b).trans (full h g rh rg).symm

#print axioms complete
#print axioms fullTest
#print axioms dualTest
end FixedProbe
end Envelope
