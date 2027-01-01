import SplitReduce
namespace Envelope
namespace HistorySplit
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryBinary

def tests (d : Nat) := if d=2 then [word 1 1] else pairs d

theorem large (p : word a b∈pairs d) : word a b∈tests d := by
  have t := p
  obtain ⟨_,_,_,_,_,_,_⟩ := member.mp t
  unfold tests
  rw [ite_eq_right (by omega)]
  exact p

theorem base (l : 2≤d) : Wide (listed (tests d)) 2 := by
  by_cases t : d=2
  · exact ⟨word 1 1,by simp [t,listed,tests],by decide⟩
  exact ⟨word 1 2,large (member.mpr ⟨1,2,by decide,by decide,by omega,by decide,rfl⟩),by decide⟩

theorem balanced (s : (List.replicate a x ++ List.replicate a y).Perm w) :
    Matches (word 1 1) w :=
  scaled (t:=a) (by simp) (by simp) (by decide) (by decide) s

theorem enough : Implies (listed (tests d)) (target d) := by
  apply unitLaw.mpr
  apply rawLaw.mpr
  intro w t m
  have l := bounded t
  obtain ⟨x,y,_,_,_,p,e,h,s⟩ := form m t.2.1
  rcases Nat.eq_or_lt_of_le e with rfl|b
  · have z := base (Nat.le_trans (HistoryShape.two m) l)
    have u : Implies (listed (tests d)) (One (word 1 1)) :=
      HistoryWidth.sufficient z (fun v q a => own (positive a) (by obtain rfl : v=word 1 1 := q;decide))
    have r : Implies (One (word 1 1)) (One w) :=
      unitLaw.mpr ((oneMatch m).mpr (balanced s))
    exact (HistoryAtom.target m).mp (unitLaw.mp (compose u r))
  obtain ⟨i,j,k,c,q,y,u,z⟩ := HistorySplit.reduce p b (Nat.le_trans (Nat.le_of_eq h) l)
  exact ⟨_,large c,HistorySplit.scaled u z q (Nat.le_of_lt y) s⟩

theorem basis (d : Nat) : Basis (target d) (tests d) := by
  apply HistoryBasis.sufficient
  · refine ⟨enough,?_⟩
    by_cases r : d=2
    · subst d
      apply unitLaw.mpr
      apply rawLaw.mpr
      intro w p m
      have : w=word 1 1 := by simpa [listed,tests] using p
      subst w
      exact requested m (by decide) (by decide)
    simpa [tests,r] using (demanded (d:=d))
  by_cases r : d=2
  · simp only [r,tests,ite_true]
    intro w p
    have : w=word 1 1 := by simpa using p
    subst w
    exact ⟨both (by decide) (by decide),by simp⟩
  simpa [tests,r] using essential d

#print axioms base
#print axioms enough
#print axioms basis
end HistorySplit
end Envelope
