import TipsPaths
namespace Envelope
namespace HistoryTips
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

variable {F : Nat → Nat}

theorem oldPath (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F)) (p : i∈v) (l : c<B) :
    Path (fork w v B a F) H (tip B 0 i) c n ↔ ∃ d, H (F i) c d ∧ n=d+1 := by
  rw [path h s o p]
  have r : c≠tip B 0 i := by unfold tip;omega
  have z : c∉spare w v B 0 := low (by omega)
  simp [r,z]

theorem add (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F)) (p : u⊆v) (l : c<B) :
    Sum (Path (fork w v B a F) H) (u.map (tip B 0)) c n ↔
    ∃ t, Sum H (u.map F) c t ∧ n=t+u.length := by
  induction u generalizing n with
  | nil => simp [Sum]
  | cons i u ih =>
    have t : u⊆v := fun _ m => p (List.mem_cons_of_mem _ m)
    simp only [List.map_cons,Sum,oldPath h s o (p (by simp : i∈i::u)) l,ih t,List.length_cons]
    constructor
    · rintro ⟨_,_,⟨j,q,rfl⟩,⟨t,r,rfl⟩,rfl⟩
      exact ⟨j+t,⟨_,_,q,r,rfl⟩,by omega⟩
    rintro ⟨_,⟨j,t,q,r,rfl⟩,rfl⟩
    exact ⟨j+1,t+u.length,⟨_,q,rfl⟩,⟨_,r,rfl⟩,by omega⟩

theorem below (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F)) (m : Mixed v)
    (q : Sum (Path (fork w v B a F) H) (v.map (tip B 0)) c n) : c<B := by
  apply Classical.byContradiction
  intro z
  have p : ∀ i∈v, c=tip B 0 i ∨ (i=a ∧ c∈spare w v B 0) := by
    intro i b
    obtain ⟨_,t⟩ := Copies.common q _ (List.mem_map_of_mem b)
    rcases (path h s o b).mp t with e|⟨_,e,_⟩|e
    · exact .inl e.1
    · exact (z (h.row _ _ _ e).2).elim
    exact .inr ⟨e.1,e.2.1⟩
  obtain ⟨i,b,d⟩ := other (x:=a) m
  obtain ⟨j,t,e⟩ := other (x:=i) m
  have g := (p i b).resolve_right (fun u => d u.1)
  rcases p j t with r|r
  · exact e (HistoryShape.distinct v B 0 j t i b (r.symm.trans g))
  exact HistoryShape.kept b (g ▸ r.2)

#print axioms oldPath
#print axioms add
#print axioms below
end HistoryTips
end Envelope
