import StaticColors
namespace Diagnostic
open Shared Receipts Receipts.Policy Classical
variable {P K C L : Type} {n : Nat} {D : Signal P C} {k : P → K} {t A f g : Mask P}
  {R : Family P} {v w : K → L}

def NonemptyCalls : {n : Nat} → Query P C L n → Prop
  | _, .stop => True
  | _, .ask t rest => (∃ x, t x) ∧ ∀ r, NonemptyCalls (rest r)

theorem restrictPay {S : Family P} {B : Mask P} (p : Pay D k n R A)
    (s : ∀ i, S i → R i) (e : Sub A B) : Pay D k n S B := by
  induction n generalizing R S A B with
  | zero =>
    refine ⟨fun i j a b => p.1 i j (s i a) (s j b),?_⟩
    intro i a x m
    obtain ⟨y,z,u⟩ := p.2 _ (s i a) _ m
    exact ⟨y,e y z,u⟩
  | succ n ih =>
    obtain ⟨q,a,b⟩ := p
    exact ⟨q,ih a (fun i r => ⟨s i r.1,r.2⟩) (fun x r => Or.imp_left (e x) r),
      fun c => ih (b c) (fun i r => ⟨s i r.1,r.2⟩) e⟩

theorem chooseTest (x : P) (p : Pay D k (n+1) R A) :
    ∃ t, (∃ y, t y) ∧ Pay D k n (yes R t) (add A t) ∧ ∀ c, Pay D k n (bucket D R t c) A := by
  obtain ⟨t,s,b⟩ := p
  by_cases z : ∃ y, t y
  · exact ⟨t,z,s,b⟩
  have h : Pay D k n R A := restrictPay s
    (fun i a => ⟨a,fun y m => False.elim (z ⟨y,m⟩)⟩)
    (fun y a => a.resolve_right (fun m => z ⟨y,m⟩))
  exact ⟨fun _ => True,⟨x,trivial⟩,restrictPay h (fun _ a => a.1) (fun _ r => .inl r),
    fun _ => restrictPay h (fun _ a => a.1) (fun _ r => r)⟩

theorem cleanCompile (x : P) (varied : Variety L) (p : Pay D k n R A) :
    ∃ tree : Query P C L n, NonemptyCalls tree ∧ ∀ v, Correct D k R A v tree := by
  induction n generalizing R A with
  | zero => exact ⟨.stop,trivial,fun _ => (lastD varied).mpr p⟩
  | succ n ih =>
    obtain ⟨t,m,s,e⟩ := chooseTest x p
    obtain ⟨l,h,b⟩ := ih s
    let r (c : C) := choose (ih (e c))
    refine ⟨.ask t (Sum.elim (fun _ => l) r),⟨m,?_⟩,fun v => (next _).mpr ⟨b v,?_⟩⟩
    · rintro (u|c)
      · exact h
      · exact (choose_spec (ih (e c))).1
    · exact fun c => (choose_spec (ih (e c))).2 v

theorem release (x : P) (v0 : L) (varied : Variety L) (color : Mask P → C)
    (proper : ∀ f, R f → f≠nilMask) (gap : Gap id R) (n : Nat) :
    (∃ tree : Query P C L (n+2), NonemptyCalls tree ∧
      ExactD (fun _ f => color f) id (withNone R) tree) ↔
      Find (fun _ f => color f) (n+1) R := by
  have q := (universal v0 varied proper (hardOfGap gap)).mp (stable color) R (fun _ a => a) n
  constructor
  · rintro ⟨tree,_,ok⟩; exact q.mp ⟨tree,ok⟩
  · intro h
    obtain ⟨tree,u,a⟩ := cleanCompile x varied ((complete v0 varied).mp (q.mpr h))
    exact ⟨tree,u,(start tree).mpr a⟩

#print axioms release
end Diagnostic
