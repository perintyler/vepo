import RankedMenu
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

open Transcript
variable {ys zs : Word}

theorem routeDown (g : Listed I B xs) (t : Test) (v : Bool) :
    Listed I B (part xs t v) := fun _ u => g _ (inside.mp u).1

theorem complete (h : Below (visible ids) B) (g : Listed (visible ids) B xs)
    (d : xs.Nodup) (p : Policies (visible ids) B)
    (t : Tree (Request (visible ids) B) Bool Nat)
    (ok : ∀ i∈xs, readout (bit p i) t=i ∧ (trace (bit p i) t).length≤k) :
    can ids k xs=true := by
  induction t generalizing k xs with
  | stop x =>
    have r : xs ⊆ [x] := fun _ u => List.mem_singleton.mpr (ok _ u).1.symm
    have l : xs.length≤1 := d.length_le_of_subset r
    cases k <;> simp [can,l]
  | ask q next ih =>
    cases k with
    | zero =>
      have : xs=[] := by
        cases xs with
        | nil => rfl
        | cons i xs =>
          have := (ok i List.mem_cons_self).2
          simp [trace] at this
      simp [can,this]
    | succ k =>
      obtain ⟨r,m,u⟩ := represents (t:=fun i => bit p i q) g (classified h p q)
      have w : ∀ b, can ids k (part xs r b)=true := by
        intro b
        apply ih b (routeDown g r b) (d.filter _)
        intro i a
        obtain ⟨e,v⟩ := inside.mp a
        have z := ok i e
        rw [readout,trace,←u i e,v,List.length_cons] at z
        exact ⟨z.1,Nat.le_of_succ_le_succ z.2⟩
      rw [can,Bool.or_eq_true]
      exact .inr (List.any_eq_true.mpr ⟨r,m,by simp [w]⟩)

theorem necessary (h : Below (visible ids) B) (g : Listed (visible ids) B xs)
    (d : xs.Nodup) (p : Policies (visible ids) B) (a : ForkTests.Possible xs (bit p) e k) :
    can ids (k-e) xs=true := by
  obtain ⟨t,b⟩ := a
  exact complete h g d p (Retry.burn e t) (fun _ m => Retry.first (b _ m))

#print axioms necessary
end RankedFork
end Envelope
