import SignedShift
namespace Envelope
namespace SignedFace
open Copies MaxKey Residual Cells
variable {I : Nat → Prop} {H G : Row} {s u v w r t : Word} {i j : Nat} {n : Int}

theorem whole (o : Over I w) (l : 2 ≤ w.length) {m : Nat} (b : Best H w i m) :
    Face I H w w [] i m := by
  have p : Picks H w i := ⟨l,m,b⟩
  have e := b.2 _ _ (rawCost p).1
  have h := Copies.lower b.1
  refine ⟨realized o p (fun _ y => y),?_,fun d z => ?_⟩
  · simp [val,cost] at *
    unfold Before at e
    omega
  have r : Copies.Common H w d := fun _ y => reached (z _ y)
  have := b.2 _ _ (realize r)
  simp only [val,show cost H [] d = 0 from rfl,Before] at *
  omega

theorem fromFace {m : Nat} (b : Face I H w w [] i m) : Sum H w i m := by
  have r : Copies.Common H w i := fun _ y => reached (b.1 _ y)
  have e := b.2.1
  have z : m = cost H w i := by
    simp only [val,show cost H [] i = 0 from rfl] at e
    omega
  rw [z]
  exact realize r

theorem recover (o : Over I w) (l : 2 ≤ w.length) {m : Nat} :
    Best H w i m ↔ Face I H w w [] i m ∧
    ∀ d, Face I H w w [] d m → i ≤ d := by
  constructor
  · intro b
    refine ⟨whole o l b,fun d h => ?_⟩
    have := b.2 _ _ (fromFace h)
    unfold Before at this
    omega
  rintro ⟨f,g⟩
  have t := fromFace f
  refine ⟨t,fun d k s => ?_⟩
  obtain ⟨c,r,y⟩ := attain s
  have u := whole o l y
  have a := f.2.2 _ u.1
  rw [u.2.1] at a
  have z := y.2 _ _ t
  have e := y.2 _ _ s
  unfold Before at *
  have eq : r=m := by omega
  subst r
  have := g _ u
  omega

theorem pure : Pure I H G ↔ SameFaces I H G := by
  refine ⟨forward,fun h w o l i m => ?_⟩
  have z : w ≠ [] := fun e => by simp [e] at l
  have f := h w z o w [] (fun _ y => y) (List.nil_subset _)
  simp only [recover o l,f]

theorem history {B : Nat} (h : Bound I H B) (g : Bound I G B) :
    Substitutable I H G ↔ Leaves.ReachEq I H G ∧ SameFaces I H G := by
  rw [Duel.history h g,pure]

theorem floorLaw (a : Pure I H G) (b : s ≠ []) (o : Over I s) (x : u ⊆ s) (y : v ⊆ s) :
    (∀ j, Present I H s j → n ≤ val H u v j) ↔
    (∀ j, Present I G s j → n ≤ val G u v j) := by
  constructor
  · intro f j z
    obtain ⟨k,p,e⟩ := lower a b o x y z
    have := f _ p
    omega
  intro f j z
  obtain ⟨k,p,e⟩ := lower (Prices.symmetric a) b o x y z
  have := f _ p
  omega

#print axioms pure
#print axioms history
#print axioms floorLaw
end SignedFace
end Envelope
