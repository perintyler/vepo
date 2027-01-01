import DirectReplay
namespace Envelope
namespace DirectSum
open Transcript
variable {X D α β : Type} [DecidableEq X] {m k : Nat} {x y : X}

noncomputable def fee (m : Nat) (F : X → Nat → α) (x : X) :=
  ((Target.active m (F x)).length+1)/2
noncomputable def total (m : Nat) (es : Events D X) (F : X → Nat → α) :=
  ((ids es).map (fee m F)).sum

abbrev Plan (X D α : Type) := Tree (Request X) Reply (Events D α)
def Correct (m : Nat) (es : Events D X) (F : X → Nat → α) (t : Plan X D α) :=
  ∀ world : X → Nat, (∀ x, world x ≤ m) → readout (oracle m world) t = output es F world

variable {es : Events D X} {F : X → Nat → α} {t : Plan X D α}

theorem perTag (h : Correct m es F t) (v : x ∈ ids es) :
    fee m F x ≤ ((trace (oracle m (fun _ => 0)) t).map Prod.fst).count x := by
  let g : Target.Plan (Events D α) := fun _ _ => restrict m x t
  have y : Target.Correct m (fun a => output es F (solo x a)) g := by
    intro a l
    exact (fixedOthers t m a x).1.trans (h _ (fun i => by unfold solo;split <;> omega))
  have z := Target.lowerBound y
  rw [effect F v] at z
  change _ ≤ 2*(trace (Target.observe m 0) (restrict m x t)).length at z
  rw [(fixedOthers t m 0 x).2,show solo x 0=(fun _ => 0) by funext i;simp [solo]] at z
  unfold fee
  omega

omit [DecidableEq X] in
theorem monotone (xs : List X) (f g : X → Nat) (h : ∀ x ∈ xs, f x ≤ g x) :
    (xs.map f).sum ≤ (xs.map g).sum := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons x xs ih =>
    simp only [List.map_cons,List.sum_cons]
    exact Nat.add_le_add (h _ List.mem_cons_self) (ih (fun _ b => h _ (List.mem_cons_of_mem _ b)))

theorem lowerBound (h : Correct m es F t) :
    total m es F ≤ (trace (oracle m (fun _ => 0)) t).length := by
  let ys := (trace (oracle m (fun _ => 0)) t).map Prod.fst
  have b := monotone (ids es) (fee m F) (fun x => ys.count x) (fun _ v => perTag h v)
  exact Nat.le_trans b (Nat.le_trans (disjoint _ _ (distinct es)) (Nat.le_of_eq (List.length_map Prod.fst)))

#print axioms lowerBound
end DirectSum
end Envelope
