import Delay
namespace Diagnostic
open Shared Receipts Receipts.Policy Classical
variable {P K C L : Type} {n : Nat} {D : Signal P C} {k : P → K} {t A f g : Mask P}
  {R : Family P} {v w : K → L}

theorem binary (p : Solve k 1 R A) : Pay D k 1 R A := by
  obtain ⟨t,s,b⟩ := p
  refine ⟨t,s,fun c => ?_⟩
  exact restrict (n:=0) (R:=no R t) (A:=A) (key:=k) b
    (S:=bucket D R t c) (B:=A) (fun _ a => ⟨a.1,a.2.1⟩) (fun _ x => x)

theorem pairPaid (diff : f≠g) (p : paid k (common f g) f) :
    Pay D k 1 (fun i => i=f ∨ i=g) (common f g) := by
  apply binary
  apply last.mpr
  right
  by_cases z : ∃ x, ¬g x ∧ f x
  · exact ⟨g,f,⟨.inr rfl,.inl rfl,fun _ u => u.symm⟩,z,p⟩
  have s : ∀ x, ¬g x → ¬f x := fun x a m => z ⟨x,a,m⟩
  have d : ∃ x, ¬f x ∧ g x := by
    apply Classical.byContradiction
    intro b
    apply diff
    funext x
    exact propext ⟨fun a => Classical.byContradiction (fun h => s x h a),
      fun a => Classical.byContradiction (fun h => b ⟨x,h,a⟩)⟩
  exact ⟨f,g,⟨.inl rfl,.inr rfl,fun _ u => u⟩,d,
    fun x m => ⟨x,⟨s x m,m⟩,rfl⟩⟩

theorem truncationLaw (D : Signal P C) :
    Hard k R ↔ ∀ S, (∀ f, S f → R f) → ∀ A, SafeSeen S A → ∀ t,
      Pay D k (t+1) S A → Find D t S := by
  constructor
  · exact fun h _ s _ a _ p => truncateD p (fun i j u z => h i j (s _ u) (s _ z)) a
  · intro law i j a b ne p
    have z : one (fun x => x=i ∨ x=j) :=
      law (fun x => x=i ∨ x=j) (fun _ r => Or.elim r (fun e => e.symm ▸ a) (fun e => e.symm ▸ b))
        (common i j) (by rintro _ (rfl|rfl) _ m; exact m.1; exact m.2) 0
          (pairPaid ne p)
    exact ne (z _ _ (.inl rfl) (.inr rfl))

theorem hardStrict :
    let k : Bool → Unit := fun _ => ()
    let R : Family Bool := fun i => i=Eq true ∨ i=Eq false
    Hard k R ∧ ¬Gap k R := by
  dsimp
  have diff : (Eq true : Mask Bool) ≠ Eq false := by
    intro e
    exact Bool.noConfusion ((congrFun e true).mp rfl)
  constructor
  · rintro _ _ (rfl|rfl) (rfl|rfl) ne got
    · exact ne rfl
    · obtain ⟨y,⟨p,q⟩,_⟩ := got false (by decide)
      cases y <;> contradiction
    · obtain ⟨y,⟨p,q⟩,_⟩ := got true (by decide)
      cases y <;> contradiction
    · exact ne rfl
  · intro gap
    obtain ⟨_,_,h⟩ := gap _ _ (.inl rfl) (.inr rfl) diff
    exact Bool.noConfusion (h true rfl)

#print axioms truncationLaw
#print axioms hardStrict
end Diagnostic
