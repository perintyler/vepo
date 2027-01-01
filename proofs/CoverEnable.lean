import CoverSingle
namespace Envelope
namespace HistoryCover
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape FixedProbe

def Dominates (valid : (Nat → Prop) → Row → Prop) (Q P : Word → Prop) :=
  ∀ (I : Nat → Prop) H G B, Bound I H B → Bound I G B → valid I H → valid I G →
    Agree Q I H G → Agree P I H G

def AllRows (_ : Nat → Prop) (_ : Row) := True

theorem silent (l : ¬2≤w.length) : Alone I H G w := by
  intro x ix c
  simp [Picks,l]

theorem enough (a : Covers Q P) (b : Enabled P → Enabled Q) :
    Dominates AllRows Q P := by
  intro I H G B h g _ _ r w p
  by_cases m : Mixed w
  · exact mixed h g a r p m
  apply (alone h g m).mpr
  by_cases l : 2≤w.length
  · exact constants h g r (b ⟨_,p,l⟩)
  exact silent l

theorem enoughUnit (a : Covers Q P) : Dominates UnitRows Q P := by
  intro I H G B h g u v r w p
  by_cases m : Mixed w
  · exact mixed h g a r p m
  exact (alone h g m).mpr (units u v)

theorem enabled (a : Dominates AllRows Q P) (b : Enabled P) : Enabled Q := by
  apply Classical.byContradiction
  intro z
  let J := fun i : Nat => i=0
  let U : Row := fun x i n => x=0 ∧ i=0 ∧ n=0
  let V : Row := fun _ _ _ => False
  have h : Bound J U 1 := ⟨fun _ p => by unfold J at p;omega,
    fun _ _ _ p => ⟨p.1,by rw [p.2.1];decide⟩⟩
  have g : Bound J V 1 := ⟨h.visible,fun _ _ _ p => p.elim⟩
  have r : Agree Q J U V := by
    intro w t
    have l : ¬2≤w.length := fun u => z ⟨w,t,u⟩
    exact (alone h g (fun m => l (two m))).mpr (silent l)
  have c := constants (v:=[0,0]) h g (a J U V 1 h g trivial trivial r) b 0 rfl 0
  have e : UnitRows J U := ⟨by rintro _ rfl;exact ⟨rfl,rfl,rfl⟩,
    fun _ _ p => p.1.trans p.2.1.symm⟩
  obtain ⟨_,_,⟨_,_,p,_,_⟩,_⟩ := c.mp ((unitPick e rfl).mpr ⟨by decide,rfl⟩)
  exact p

#print axioms enough
#print axioms enoughUnit
#print axioms enabled
end HistoryCover
end Envelope
