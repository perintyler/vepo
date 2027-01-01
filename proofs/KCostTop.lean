import KCostLift
namespace Envelope
namespace HistoryKCost
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso

theorem toPool (p : Top k d w) : Pool k d w := ⟨p.1,by rw [p.2.1];omega,p.2.2.1⟩

theorem atTop (a : Mixed w) (e : width w=min k d) (l : w.length≤d) :
    ∃ v, Top k d v ∧ Matches v w := by
  by_cases t : k<d ∧ Uniform w
  · have h : 2≤width w := mixedLaw.mpr a
    obtain ⟨b,c⟩ := t
    have p := special (by omega : 2≤k) b
    exact ⟨_,p,(either p.1 a (p.2.1.trans e.symm)).mpr (.inr c)⟩
  exact ⟨w,⟨a,e,l,fun b c => t ⟨b,c⟩⟩,reflexive a⟩

theorem supplied (p : Pool k d w) : ∃ v, Top k d v ∧ Matches v w := by
  obtain ⟨m,s,l⟩ := p
  by_cases t : w.length<min k d
  · have b : 2≤w.length := HistoryShape.two m
    obtain ⟨v,h,_⟩ := atTop (k:=k) (d:=d) (byRange (d:=min k d) (by omega))
      (rangeWidth _) (by simp;omega)
    exact ⟨v,h,generate m (positive m) (by rw [h.2.1];omega) (fun _ => rfl)⟩
  obtain ⟨u,e,r,h⟩ := expand m (n:=min k d) (by have := widthLe w;omega) (by omega)
  obtain ⟨v,g,b⟩ := atTop (k:=k) (d:=d) (hasMixed h) e (by omega)
  exact ⟨v,g,HistoryIso.trans m b h⟩

theorem forced (q : Pool k d u) (p : Top k d w) (r : Matches u w) :
    Top k d u ∧ Profile u w := by
  have e : width u=width w := by
    have := supportLe r
    have := widthLe u
    have := p.2.1
    obtain ⟨_,_,_⟩ := q
    omega
  have h : Uniform w → Uniform u := by
    intro a
    have := p.2.2.2
    have b : d≤k := Nat.le_of_not_lt (fun t => this t a)
    apply normal
    have := p.2.1
    have := q.2.2
    have := widthLe u
    omega
  have t := HistoryIso.lift p.1 e r h
  exact ⟨⟨q.1,e.trans p.2.1,q.2.2,fun b x => p.2.2.2 b (uniformOf p.1 x t q.1)⟩,t⟩

#print axioms atTop
#print axioms supplied
#print axioms forced
end HistoryKCost
end Envelope
