import MenuJoin
namespace Envelope
namespace LiteralTest
namespace Menus
open Duel Leaves Prune
variable {I : Nat → Prop} {E F : Extension} {H G : Row} {x c n d m B K : Nat} {w : Word}

theorem chain (r : Room I E B K) (i a : Nat) (v : I i) :
    ∃ F L y, Room I F B L ∧ keeps I B E F ∧ Vis I F y ∧
      ∀ A, Bound I A B → ∀ c n, c<B →
        (Path F A y c n ↔ ∃ k, A i c k ∧ n=a+k) := by
  induction a with
  | zero =>
    refine ⟨E,K,i,r,fun _ m => ⟨m,fun _ _ _ _ => Iff.rfl⟩,Or.inl v,?_⟩
    intro A h c n _
    simp [fromOld (sep h r.late) v]
  | succ a ih =>
    obtain ⟨F,L,y,s,t,u,e⟩ := ih
    have o : Over (Vis I F) [y] := by simp [Over,u]
    refine ⟨_,_,L,addRoom s o,trans t (preserve s),Or.inr (Or.inr rfl),?_⟩
    intro A h c n b
    rw [next s o h b]
    simp only [List.mem_singleton,exists_eq_left,e A h c _ b]
    constructor
    · rintro ⟨k,⟨j,p,d⟩,f⟩
      exact ⟨j,p,by omega⟩
    rintro ⟨k,p,d⟩
    exact ⟨_,⟨k,p,rfl⟩,by omega⟩

theorem make (r : Room I E B K) (t : Item) (v : valid I t) :
    ∃ F L x, Room I F B L ∧ keeps I B E F ∧ Vis I F x ∧
      (∀ i, t=.old i → x=i) ∧ ∀ A, Bound I A B → ∀ c n, c<B →
        (Literal I F A x c n ↔ fare I A t c n) := by
  cases t with
  | old i =>
    exact ⟨E,K,i,r,fun _ m => ⟨m,fun _ _ _ _ => Iff.rfl⟩,Or.inl v,by simp,
      fun _ h _ _ _ => original (sep h r.late) v⟩
  | site a b =>
    obtain ⟨F,L,x,s,t,u,e⟩ := chain r a.i a.extra v.1
    obtain ⟨U,J,y,p,q,z,f⟩ := chain s b.i b.extra v.2
    have o : Over (Vis I U) [x,y] := by simp [Over,(q _ u).1,z]
    refine ⟨_,_,J,addRoom p o,trans t (trans q (preserve p)),Or.inr (Or.inr rfl),
      by simp,?_⟩
    intro A h c n l
    rw [fresh (Or.inr rfl),next p o (bound h) l]
    simp only [List.mem_cons,List.not_mem_nil,or_false,or_and_right,exists_or,
      exists_eq_left,(q _ u).2 _ (bound h),e _ (bound h) c _ l,f _ (bound h) c _ l,
      fare,route]
    apply or_congr <;> constructor
    all_goals
      first
      | rintro ⟨k,⟨j,h,d⟩,b⟩;exact ⟨j,h,by omega⟩
      | rintro ⟨k,h,d⟩;exact ⟨_,⟨k,h,rfl⟩,by omega⟩

#print axioms make
end Menus
end LiteralTest
end Envelope
