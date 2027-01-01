import AliasLegal
namespace Envelope
namespace HistoryAliases
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual
variable {F f : Nat → Nat}

def extra (v : Word) (i : Nat) := if i∈v then 1 else 0

theorem path (h : Bound I H B) (p : I (F i)) (l : c<B) :
    Path (buds v B F) H (rename v B F i) c n ↔
    ∃ t, H (F i) c t ∧ n=t+extra v i := by
  by_cases a : i∈v
  · rw [rename,ite_eq_left a,branch (HistoryAliases.sep h) (show (buds v B F).fresh (B+i)
      from ⟨i,a,rfl⟩)]
    have z : c≠B+i := by omega
    simp only [z,false_and,false_or,show (buds v B F).parents (B+i)=[F i] by simp [buds],
      List.mem_singleton,exists_eq_left,fromOld (HistoryAliases.sep h) p,extra,ite_eq_left a]
  simp [rename,a,fromOld (HistoryAliases.sep h) p,extra]

theorem sumLow (h : Bound I H B) (o : Over I (u.map F)) (l : c<B) :
    Sum (Path (buds v B F) H) (u.map (rename v B F)) c n ↔
      ∃ t, Sum H (u.map F) c t ∧ n=t+(u.map (extra v)).sum := by
  induction u generalizing n with
  | nil => simp [Sum]
  | cons i u ih =>
    have p : I (F i) := o _ (by simp)
    have b : Over I (u.map F) := fun _ t => o _ (List.mem_cons_of_mem _ t)
    simp only [List.map_cons,Sum,path h p l,ih b,List.sum_cons]
    constructor
    · rintro ⟨_,_,⟨j,q,rfl⟩,⟨t,r,rfl⟩,rfl⟩
      exact ⟨j+t,⟨_,_,q,r,rfl⟩,by omega⟩
    rintro ⟨_,⟨j,t,q,r,rfl⟩,rfl⟩
    exact ⟨j+extra v i,t+(u.map (extra v)).sum,⟨_,q,rfl⟩,⟨_,r,rfl⟩,by omega⟩

theorem score (h : Bound I H B) (o : Over I (u.map F)) (p : i∈u) (b : i∉v) :
    Sum (Path (buds v B F) H) (u.map (rename v B F)) c n ↔
      ∃ t, Sum H (u.map F) c t ∧ n=t+(u.map (extra v)).sum := by
  by_cases l : c<B
  · exact sumLow h o l
  constructor
  · intro a
    obtain ⟨_,r⟩ := Arms.reachable a (List.mem_map_of_mem p)
    rw [rename,ite_eq_right b,fromOld (HistoryAliases.sep h) (o _ (List.mem_map_of_mem p))] at r
    exact (l (h.row _ _ _ r).2).elim
  rintro ⟨_,q,_⟩
  obtain ⟨_,r⟩ := Arms.reachable q (List.mem_map_of_mem p)
  exact (l (h.row _ _ _ r).2).elim

#print axioms path
#print axioms sumLow
#print axioms score
end HistoryAliases
end Envelope
