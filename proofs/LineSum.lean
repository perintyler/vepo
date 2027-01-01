import LineMax
namespace Envelope
namespace HistoryLine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

variable {F : Nat → Nat}

def cost (w v : Word) (B a i : Nat) := (stem w v B a i).length+1
def offset (w v : Word) (B a : Nat) (u : Word) := (u.map (cost w v B a)).sum

theorem offsetStep : offset w v B a (i::u)=cost w v B a i+offset w v B a u := by
  simp [offset]

theorem oldPath (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F)) (p : i∈v) (l : c<B) :
    Path (line w v B a F) H (tip B 0 i) c n ↔ ∃ d, H (F i) c d ∧ n=d+cost w v B a i := by
  have r : c≠tip B 0 i := by unfold tip;omega
  have z : c∉spare w v B 0 := low (by omega)
  apply toOld (sep h) (o _ (List.mem_map_of_mem p)) (start s p)
  rw [List.mem_cons]
  intro t
  have b := t.resolve_left r
  unfold stem at b
  split at b
  · exact z b
  simp at b

theorem add (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F)) (p : u⊆v) (l : c<B) :
    Sum (Path (line w v B a F) H) (u.map (tip B 0)) c n ↔
    ∃ t, Sum H (u.map F) c t ∧ n=t+offset w v B a u := by
  induction u generalizing n with
  | nil => simp [Sum,offset]
  | cons i u ih =>
    have t : u⊆v := fun _ m => p (List.mem_cons_of_mem _ m)
    simp only [List.map_cons,Sum,oldPath h s o (p (by simp : i∈i::u)) l,ih t,offsetStep]
    constructor
    · rintro ⟨_,_,⟨j,q,rfl⟩,⟨t,r,rfl⟩,rfl⟩
      exact ⟨j+t,⟨_,_,q,r,rfl⟩,by omega⟩
    rintro ⟨_,⟨j,t,q,r,rfl⟩,rfl⟩
    exact ⟨j+cost w v B a i,t+offset w v B a u,⟨_,q,rfl⟩,⟨_,r,rfl⟩,by omega⟩

theorem below (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F)) (m : Mixed v)
    (q : Sum (Path (line w v B a F) H) (v.map (tip B 0)) c n) : c<B := by
  apply Classical.byContradiction
  intro z
  have p : ∀ i∈v, c=tip B 0 i ∨ (i=a ∧ c∈spare w v B 0) := by
    intro i b
    obtain ⟨_,t⟩ := Copies.common q _ (List.mem_map_of_mem b)
    exact inStem b h s o t (by omega)
  obtain ⟨i,b,d⟩ := other (x:=a) m
  obtain ⟨j,t,e⟩ := other (x:=i) m
  have g := (p i b).resolve_right (fun u => d u.1)
  rcases p j t with r|r
  · exact e (HistoryShape.distinct v B 0 j t i b (r.symm.trans g))
  exact HistoryShape.kept b (g ▸ r.2)

#print axioms offsetStep
#print axioms oldPath
#print axioms add
#print axioms below
end HistoryLine
end Envelope
