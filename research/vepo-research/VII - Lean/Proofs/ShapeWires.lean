import ShapeFan
namespace Envelope
namespace HistoryShape
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {F f D : Nat → Nat} {P : Nat → Bool} {B d k m i j n a b c x y z t : Nat}

open HistoryCaps

def spare (w v : Word) (B k : Nat) :=
  (w.eraseDups.filter (fun i => decide (i∉v))).map (tip B k)

def wire (w v : Word) (B k a : Nat) (F D : Nat → Nat) : Extension where
  fresh := (rails (fun i => i∈w) B k a D).fresh
  parents z :=
    if z≤B+2*k then (rails (fun i => i∈w) B k a D).parents z
    else let i := z-(B+2*k+1)
         if i∈v then F i :: rail B (decide (i=a)) (min k (D i)) ::
           (if i=a then spare w v B k else []) else []

def pull (v : Word) (F : Nat → Nat) (H : Row) : Row :=
  fun i c n => i∈v ∧ H (F i) c n

theorem pullBound (h : Bound I H B) (l : w.sum<B) (s : v⊆w) :
    Bound (fun i => i∈v) (pull v F H) B :=
  ⟨fun _ p => Nat.lt_of_le_of_lt (limit (s p)) l,
    fun _ _ _ r => ⟨r.1,(h.row _ _ _ r.2).2⟩⟩

theorem wireSep (h : Bound I H B) :
    Separate I H (wire w v B k a F D) := by
  apply Leaves.sep h
  rintro _ (u|⟨i,_,rfl⟩)
  · exact u.1
  unfold tip;omega

theorem spareMem : z∈spare w v B k ↔ ∃ i∈w, i∉v ∧ z=tip B k i := by
  simp only [spare,List.mem_map,List.mem_filter,List.mem_eraseDups,decide_eq_true_eq]
  constructor
  · rintro ⟨i,⟨u,p⟩,rfl⟩
    exact ⟨i,u,p,rfl⟩
  rintro ⟨i,u,p,rfl⟩
  exact ⟨i,⟨u,p⟩,rfl⟩

theorem connect :
    (wire w v B k a F D).parents (tip B k i) =
      if i∈v then F i :: rail B (decide (i=a)) (min k (D i)) ::
        (if i=a then spare w v B k else []) else [] := by
  simp [wire,tip,show ¬B+2*k+1+i≤B+2*k by omega]

theorem low (l : z≤B+2*k) : z∉spare w v B k := by
  rw [spareMem]
  rintro ⟨_,_,_,rfl⟩
  unfold tip at l;omega

theorem kept (u : i∈v) : tip B k i∉spare w v B k := by
  rw [spareMem]
  rintro ⟨j,_,p,t⟩
  unfold tip at t
  exact p ((show i=j by omega) ▸ u)

#print axioms pullBound
#print axioms wireSep
#print axioms connect
end HistoryShape
end Envelope
