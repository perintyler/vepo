import UnarySuffix
namespace Envelope
namespace Residual
open Prefix MaxKey Copies
variable {H : Row} {I : Nat → Prop} {u v : Word} {B : Nat}

theorem unaryFull (h : Bound I H B) (s : Strict H I)
    (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length) :
    Full H I u v NoFork ↔ maxima H u = maxima H v ∧ OldOnly H I u v := by
  constructor
  · intro t
    have emp : NoFork Prefix.empty := ⟨[],by simp,fun _ f => False.elim f⟩
    have eq := t _ (emptyLegal (n:=0) I).1 (emptyApart h) emp [] (by simp [Over])
    rw [bare,List.append_nil,List.append_nil] at eq
    exact ⟨congrArg Prod.fst eq,(unaryLaw h a b l g).mp (rawOfFull t)⟩
  rintro ⟨e,f⟩ E y z m w o
  have mx := incremental z a s o
  rw [e,← incremental z b s o] at mx
  have eq : Picks (Path E H) (u++w) = Picks (Path E H) (v++w) :=
    funext fun c => propext ((unaryLaw h a b l g).mpr f E y z m w o c)
  unfold answer
  rw [mx,eq]

theorem sharpFork :
    Full edge shown twice thrice NoFork ∧ ¬ Full edge shown twice thrice Simple := by
  have a : Over shown twice := by simp [Over,twice,shown]
  have b : Over shown thrice := by simp [Over,thrice,shown]
  have l : 2 ≤ twice.length := by decide
  have g : 2 ≤ thrice.length := by decide
  constructor
  · apply (unaryFull bound strict a b l g).mpr
    refine ⟨(sameMax edge (w:=twice) (v:=[0]) (by simp [twice])).symm,?_⟩
    intro w o c
    have t := rawOfFull sharpTwo.1 _ (emptyLegal (n:=1) shown).1 (emptyApart bound)
      (emptyLegal (n:=1) shown).2.1 w (fun _ m => .inl (o _ m)) c
    rwa [bare] at t
  intro t
  have h := (Residual.fullLaw (ok:=Simple) (fun _ y => y) bound strict a b l g).mp t
  have all := (Residual.fullLaw (ok:=fun _ => True) (fun _ _ => trivial)
    bound strict a b l g).mpr h
  exact sharpTwo.2 (fun E y z _ => all E y z trivial)

theorem hiddenBound : Bound Prefix.singleton hidden 2 := by
  refine ⟨fun _ a => by unfold Prefix.singleton at a;omega,?_⟩
  intro x c n t
  exact ⟨t.1,by unfold hidden at t;omega⟩

theorem hiddenUnit : UnitRows Prefix.singleton hidden :=
  ⟨fun x h => ⟨h,.inl ⟨h,rfl⟩⟩,fun _ _ a => by unfold hidden at a;omega⟩

theorem smaller :
    code hidden Prefix.singleton twice = code hidden Prefix.singleton thrice ∧
    Prefix.key hidden twice ≠ Prefix.key hidden thrice := by
  have a : Over Prefix.singleton twice := by simp [Over,twice,Prefix.singleton]
  have b : Over Prefix.singleton thrice := by simp [Over,thrice,Prefix.singleton]
  have r : Strict hidden Prefix.singleton := by simp [Strict,Prefix.singleton,Above];intros;omega
  refine ⟨(codeLaw (ok:=fun _ => True) (fun _ _ => trivial)
    hiddenBound r a b (by decide) (by decide)).mp hiddenFailure.1,?_⟩
  intro eq
  exact hiddenFailure.2 (columnLaw.mp (congrArg Prod.snd eq))

#print axioms unaryFull
#print axioms sharpFork
#print axioms smaller
end Residual
end Envelope
