import ShapeLegal
namespace Envelope
namespace HistoryShape
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {F f D : Nat → Nat} {P : Nat → Bool} {B d k m i j n a b c x y z t : Nat}

open HistoryCaps

variable {b' : Bool}

theorem sameRail (h : Bound I H B) (l : w.sum<B) (s : v⊆w) (p : j≤k) :
    Path (wire w v B k a F D) H (rail B b' j) c n ↔
    Path (rails (fun i => i∈v) B k a D) (pull v F H) (rail B b' j) c n := by
  induction j generalizing n with
  | zero =>
    rw [branch (wireSep h) (.inl (railRange p)),
        branch (apartRails (pullBound h l s)) (.inl (railRange p))]
    simp [wire,rails,rail]
  | succ j ih =>
    have r := railRange (B:=B) (b':=b') p
    have t : (wire w v B k a F D).parents (rail B b' (j+1))=[rail B b' j] := by
      simp only [wire,ite_eq_left r.2,stepRail p]
    rw [branch (wireSep h) (.inl r),t,
        branch (apartRails (pullBound h l s)) (.inl r),stepRail p]
    simp only [List.mem_singleton,exists_eq_left,ih (by omega)]

theorem dropped (h : Bound I H B) (u : i∈w) (t : i∉v) :
    Path (wire w v B k a F D) H (tip B k i) c n ↔ c=tip B k i ∧ n=0 := by
  rw [branch (wireSep h) (.inr ⟨i,u,rfl⟩),connect,ite_eq_right t]
  simp

theorem active (h : Bound I H B) (l : w.sum<B) (s : v⊆w)
    (o : Over I (v.map F)) (p : i∈v) :
    Path (wire w v B k a F D) H (tip B k i) c n ↔
      Path (rails (fun i => i∈v) B k a D) (pull v F H) (tip B k i) c n ∨
      (i=a ∧ c∈spare w v B k ∧ n=1) := by
  have e : ∀ y∈(if i=a then spare w v B k else []), ∀ m,
      Path (wire w v B k a F D) H y c m ↔ c=y ∧ m=0 := by
    intro y u m
    split at u
    · rw [branch (wireSep h) (spareFresh u).1,(spareFresh u).2]
      simp
    simp at u
  rw [branch (wireSep h) (.inr ⟨i,s p,rfl⟩),connect,ite_eq_left p,
    branch (apartRails (pullBound h l s)) (.inr ⟨i,p,rfl⟩),tipParents]
  simp only [List.mem_cons,List.not_mem_nil,or_false,or_and_right,exists_or,exists_eq_left,
    fromOld (wireSep h) (o _ (List.mem_map_of_mem p)),
    fromOld (apartRails (pullBound h l s)) p,
    sameRail h l s (Nat.min_le_left k (D i)),pull,p,true_and]
  have q : (∃ y∈(if i=a then spare w v B k else []), ∃ m,
      Path (wire w v B k a F D) H y c m ∧ n=m+1) ↔ (i=a ∧ c∈spare w v B k ∧ n=1) := by
    constructor
    · rintro ⟨y,u,m,r,rfl⟩
      obtain ⟨rfl,rfl⟩ := (e _ u m).mp r
      split at u
      · exact ⟨by assumption,u,rfl⟩
      simp at u
    rintro ⟨rfl,u,rfl⟩
    have t : c∈(if i=i then spare w v B k else []) := by simpa
    exact ⟨_,t,0,(e c t 0).mpr ⟨rfl,rfl⟩,rfl⟩
  rw [q]
  simp only [or_assoc]

#print axioms sameRail
#print axioms active
end HistoryShape
end Envelope
