import ScheduleReplay
namespace Envelope
namespace HistoryTips
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

variable {F : Nat → Nat}

def fork (w v : Word) (B a : Nat) (F : Nat → Nat) : Extension where
  fresh z := ∃ i∈w, z=tip B 0 i
  parents z :=
    let i := z-(B+1)
    if i∈v then F i :: (if i=a then spare w v B 0 else []) else []

theorem parents :
    (fork w v B a F).parents (tip B 0 i)=
      if i∈v then F i :: (if i=a then spare w v B 0 else []) else [] := by
  simp [fork,tip]

theorem sep (h : Bound I H B) : Separate I H (fork w v B a F) :=
  Leaves.sep h (by rintro _ ⟨i,_,rfl⟩;unfold tip;omega)

theorem root (p : z∈spare w v B 0) :
    (fork w v B a F).fresh z ∧ (fork w v B a F).parents z=[] := by
  obtain ⟨i,t,r,rfl⟩ := spareMem.mp p
  exact ⟨⟨i,t,rfl⟩,by rw [parents,ite_eq_right r]⟩

theorem legal (o : Over I (v.map F)) : Legal I (fork w v B a F) := by
  constructor
  · refine ⟨B+2+w.sum,?_⟩
    rintro _ ⟨x,p,rfl⟩
    have := HistoryShape.limit p
    unfold tip;omega
  refine ⟨fun z => if z∈spare w v B 0 then 0 else 1,?_⟩
  rintro _ ⟨x,p,rfl⟩ y q
  rw [parents] at q
  split at q
  · next b =>
    rcases List.mem_cons.mp q with rfl|q
    · exact .inl (o _ (List.mem_map_of_mem b))
    split at q
    · exact .inr ⟨(root q).1,by simp [q,HistoryShape.kept b]⟩
    simp at q
  simp at q

#print axioms parents
#print axioms sep
#print axioms root
#print axioms legal
end HistoryTips
end Envelope
