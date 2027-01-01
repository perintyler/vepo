import DirectOptimum
namespace Envelope
namespace DirectSum
open Transcript
variable {X D α β : Type} [DecidableEq X] {m k : Nat} {x y : X}

def Axis (m : Nat) (es : Events D X) (F : X → Nat → α) (legal : (X → Nat) → Prop) :=
  legal (fun _ => 0) ∧
  ∀ x ∈ ids es, ∀ a ∈ Target.active m (F x), legal (solo x a)

variable {es : Events D X} {F : X → Nat → α} {t : Plan X D α}
variable {legal : (X → Nat) → Prop}

theorem axisLower (axis : Axis m es F legal)
    (h : ∀ world, legal world → readout (oracle m world) t=output es F world) :
    total m es F ≤ (trace (oracle m (fun _ => 0)) t).length := by
  let ys := (trace (oracle m (fun _ => 0)) t).map Prod.fst
  have per (x) (v : x ∈ ids es) : fee m F x ≤ ys.count x := by
    let u := restrict m x t
    let d := Target.emulate m u
    have z (i) (g : legal (solo x i)) :
        readout (Target.deep m i) d = output es F (solo x i) :=
      (Target.simulate m i u).1.trans ((fixedOthers t m i x).1.trans (h _ g))
    have zero : solo x 0 = (fun _ => 0) := by funext i;simp [solo]
    have apart (i) (p : i ∈ Target.active m (F x)) :
        readout (Target.deep m 0) d ≠ readout (Target.deep m i) d := by
      rw [z 0 (by rw [zero];exact axis.1),z i (axis.2 x v i p)]
      rw [← effect F v] at p
      exact Ne.symm (Target.membership.mp p).2
    have r : (Target.active m (F x)).Nodup :=
      List.Nodup.sublist List.filter_sublist List.nodup_range'
    have b := Transcript.count (Target.deep m 0) (Target.deep m) d _ (Target.tag m)
      r (fun _ _ _ e => Target.hit e) apart
    rw [(Target.simulate m 0 u).2,(fixedOthers t m 0 x).2,zero] at b
    unfold fee ys
    omega
  have b := monotone (ids es) (fee m F) (fun x => ys.count x) per
  exact Nat.le_trans b (Nat.le_trans (disjoint _ _ (distinct es))
    (Nat.le_of_eq (List.length_map Prod.fst)))

#print axioms axisLower
end DirectSum
end Envelope
