import SolverLaw
namespace Envelope
namespace HistoryLeast
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver

def gaps (T S : List Word) :=
  (HistorySolver.project (span S) S).filter fun v => !(T.any fun u => supplies u v)

theorem gapLaw : v∈gaps T S ↔ v∈HistorySolver.project (span S) S ∧ Miss (listed T) (listed S) v := by
  rw [gaps,List.mem_filter]
  constructor
  · rintro ⟨p,a⟩
    have h := HistorySolver.member p
    refine ⟨p,⟨h.1,Nat.le_refl _,h.2.2⟩,?_⟩
    rintro ⟨u,t,b⟩
    have x : T.any (fun w => supplies w v)=true :=
      List.any_eq_true.mpr ⟨_,t,(suppliesLaw h.1).mpr b⟩
    simp [x] at a
  rintro ⟨p,q,z⟩
  have x : T.any (fun w => supplies w v)≠true := by
    intro h
    obtain ⟨u,t,b⟩ := List.any_eq_true.mp h
    exact z ⟨_,t,(suppliesLaw q.1).mp b⟩
  exact ⟨p,by simp [x]⟩

theorem size (q : Targets k (listed S) v) : v.length≤span S := by
  obtain ⟨_,_,u,⟨_,w,p,h⟩,f,rfl⟩ := q
  rw [List.length_map]
  exact Nat.le_trans (faceLe h) (leSpan p)

theorem found (q : Miss (listed T) (listed S) v) :
    code v∈gaps T S ∧ width (code v)=width v ∧ (code v).length=v.length := by
  have p : Targets (span S) (listed S) v :=
    ⟨q.1.1,Nat.le_trans (widthLe v) (size q.1),q.1.2.2⟩
  obtain ⟨a,b⟩ := codeInList p
  have r : Matches v (code v) := ⟨_,.inl rfl,p.1,fun i => v.eraseDups.idxOf i,fun _ => rfl⟩
  refine ⟨gapLaw.mpr ⟨a,⟨hasMixed b,Nat.le_refl _,(HistorySolver.member a).2.2⟩,?_⟩,
    Nat.le_antisymm (supportLe r) (supportLe b),List.length_map _⟩
  rintro ⟨w,t,h⟩
  exact q.2 ⟨w,t,HistoryIso.trans p.1 h b⟩

#print axioms gapLaw
#print axioms size
#print axioms found
end HistoryLeast
end Envelope
