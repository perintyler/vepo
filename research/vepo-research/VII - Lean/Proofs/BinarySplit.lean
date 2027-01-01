import BinaryMass
namespace Envelope
namespace HistoryBinary
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface

def flag (i x : Nat) := if x=i then 1 else 0

theorem flagged (i : Nat) (w : Word) : (w.map (flag i)).count 1=w.count i := by
  induction w with
  | nil => simp
  | cons x w ih =>
    rw [List.map_cons,List.count_cons,ih,List.count_cons]
    by_cases p : x=i <;> simp [flag,p]

theorem splitMixed (m : Mixed w) (p : i∈w) : Mixed (w.map (flag i)) := by
  obtain ⟨x,a,y,b,d⟩ := m
  refine ⟨1,List.mem_map.mpr ⟨i,p,by simp [flag]⟩,0,?_,by decide⟩
  by_cases z : x=i
  · exact List.mem_map.mpr ⟨y,b,by simp [flag,show y≠i by grind]⟩
  exact List.mem_map.mpr ⟨x,a,by simp [flag,z]⟩

theorem flagWidth (w : Word) (i : Nat) : width (w.map (flag i))≤2 := by
  apply overCap (I:=members [0,1]) (capLaw.mpr (by decide))
  intro x p
  obtain ⟨j,t,rfl⟩ := List.mem_map.mp p
  simp [members,flag]
  exact (Classical.em _).symm

def Splits (P : Policy) (v : Word) :=
  ∃ w, P w ∧ Mixed w ∧ ∃ i∈w, v=w.map (flag i)

theorem flags (a : 2≤k) (p : Splits P v) : Targets k P v := by
  obtain ⟨w,t,m,i,b,rfl⟩ := p
  exact ⟨splitMixed m b,Nat.le_trans (flagWidth _ _) a,w,⟨m,w,t,.inl rfl⟩,_,rfl⟩

#print axioms flagged
#print axioms splitMixed
#print axioms flagWidth
#print axioms flags
end HistoryBinary
end Envelope
