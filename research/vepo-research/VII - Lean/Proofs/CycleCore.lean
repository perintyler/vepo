import BudgetGraphLeast
namespace Envelope
namespace HistoryAcyclic
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth
variable {on detour : Bool}

def skew := listed [[0,0,1]]
def pairTest := listed [[0,1]]

def loopRow (a : Nat) : Row := fun i j t =>
  Visible i ∧ ((i=j ∧ t=0) ∨ (i=0 ∧ j=1 ∧ t=a) ∨ (i=1 ∧ j=0 ∧ t=3))

theorem box (a : Nat) : Bound Visible (loopRow a) 2 := by
  refine ⟨fun _ p => p,?_⟩
  rintro i j t ⟨p,q⟩
  exact ⟨p,by unfold Visible at p;omega⟩

theorem unitsLoop (l : 0<a) : UnitRows Visible (loopRow a) :=
  ⟨fun _ t => ⟨t,.inl ⟨rfl,rfl⟩⟩,fun _ _ p => by unfold loopRow at p;omega⟩

theorem complete (a : Nat) (p : Visible i) (q : Visible j) : Reach (loopRow a) i j := by
  unfold Visible at *
  refine ⟨if i=j then 0 else if i=0 then a else 3,p,?_⟩
  split <;> try split
  all_goals omega

theorem commonPick (a : Picks H w x) (b : Picks G w x) :
    ∀ c, Picks H w c ↔ Picks G w c :=
  fun _ => ⟨fun p => Prune.uniquePick a p ▸ b,fun p => Prune.uniquePick b p ▸ a⟩

theorem pick0 : Picks (loopRow 3) [0,1] 0 := by
  refine ⟨by decide,3,⟨0,3,by simp [loopRow,Visible],⟨3,0,by simp [loopRow,Visible],rfl,rfl⟩,rfl⟩,?_⟩
  rintro i t ⟨u0,v0,p0,⟨u1,v1,p1,r,e1⟩,e0⟩
  simp only [loopRow,Visible,Sum,Before] at *
  omega

theorem pick1 : Picks (loopRow 2) [0,1] 1 := by
  refine ⟨by decide,2,⟨2,0,by simp [loopRow,Visible],⟨0,0,by simp [loopRow,Visible],rfl,rfl⟩,rfl⟩,?_⟩
  rintro i t ⟨u0,v0,p0,⟨u1,v1,p1,r,e1⟩,e0⟩
  simp only [loopRow,Visible,Sum,Before] at *
  omega

theorem pick2 : Picks (loopRow 3) [0,0,1] 0 := by
  refine ⟨by decide,3,⟨0,3,by simp [loopRow,Visible],⟨0,3,by simp [loopRow,Visible],⟨3,0,by simp [loopRow,Visible],rfl,rfl⟩,rfl⟩,rfl⟩,?_⟩
  rintro i t ⟨u0,v0,p0,⟨u1,v1,p1,⟨u2,v2,p2,r,e2⟩,e1⟩,e0⟩
  simp only [loopRow,Visible,Sum,Before] at *
  omega

theorem pick3 : Picks (loopRow 2) [0,0,1] 0 := by
  refine ⟨by decide,3,⟨0,3,by simp [loopRow,Visible],⟨0,3,by simp [loopRow,Visible],⟨3,0,by simp [loopRow,Visible],rfl,rfl⟩,rfl⟩,rfl⟩,?_⟩
  rintro i t ⟨u0,v0,p0,⟨u1,v1,p1,⟨u2,v2,p2,r,e2⟩,e1⟩,e0⟩
  simp only [loopRow,Visible,Sum,Before] at *
  omega

theorem pick4 : Picks (loopRow 3) [1,1,0] 1 := by
  refine ⟨by decide,3,⟨0,3,by simp [loopRow,Visible],⟨0,3,by simp [loopRow,Visible],⟨3,0,by simp [loopRow,Visible],rfl,rfl⟩,rfl⟩,rfl⟩,?_⟩
  rintro i t ⟨u0,v0,p0,⟨u1,v1,p1,⟨u2,v2,p2,r,e2⟩,e1⟩,e0⟩
  simp only [loopRow,Visible,Sum,Before] at *
  omega

theorem pick5 : Picks (loopRow 2) [1,1,0] 1 := by
  refine ⟨by decide,2,⟨0,2,by simp [loopRow,Visible],⟨0,2,by simp [loopRow,Visible],⟨2,0,by simp [loopRow,Visible],rfl,rfl⟩,rfl⟩,rfl⟩,?_⟩
  rintro i t ⟨u0,v0,p0,⟨u1,v1,p1,⟨u2,v2,p2,r,e2⟩,e1⟩,e0⟩
  simp only [loopRow,Visible,Sum,Before] at *
  omega

#print axioms box
#print axioms unitsLoop
#print axioms complete
#print axioms commonPick
#print axioms pick0
#print axioms pick1
#print axioms pick2
#print axioms pick3
#print axioms pick4
#print axioms pick5
end HistoryAcyclic
end Envelope
