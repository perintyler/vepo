import MenuChain
namespace Envelope
namespace LiteralTest
namespace Menus
open Duel Leaves Prune
variable {I : Nat → Prop} {E F : Extension} {H G : Row} {x c n d m B K : Nat} {w : Word}

theorem invariant (r : Room I E B K) {L} (s : Room I F B L)
    (q : keeps I B E F) (o : Over (Vis I E) w) (h : Bound I H B) :
    Sum (Literal I F H) w c n ↔ Sum (Literal I E H) w c n := by
  induction w generalizing n with
  | nil => rfl
  | cons x xs ih =>
    have v := o x (by simp)
    have e (m : Nat) : Literal I F H x c m ↔ Literal I E H x c m := by
      have a := q _ v
      rcases v with i|f
      · rw [original (sep h s.late) i,original (sep h r.late) i]
      have b := Or.resolve_left a.1 (fun i => (sep h r.late).1 x i f)
      rw [fresh b,fresh f,a.2 _ (bound h)]
    have u : Over (Vis I E) xs := fun _ m => o _ (List.mem_cons_of_mem _ m)
    simp only [Sum,e,ih u]

theorem realize (I : Nat → Prop) (B : Nat) (ts : List Item) (v : ok I ts) :
    ∃ E K w, Room I E B K ∧ Over (Vis I E) w ∧ w.length=ts.length ∧
      (∀ i, Item.old i∈ts → i∈w ∧ I i) ∧
      ∀ A, Bound I A B → ∀ c n, c<B → (Sum (Literal I E A) w c n ↔ total I A ts c n) := by
  induction ts with
  | nil => exact ⟨_,_,[],baseRoom I B,by simp [Over],rfl,by simp,fun _ _ _ _ _ => Iff.rfl⟩
  | cons t ts ih =>
    obtain ⟨E,K,w,r,o,l,b,f⟩ := ih (fun _ m => v _ (List.mem_cons_of_mem t m))
    have a := v t (by simp)
    obtain ⟨F,L,x,s,q,u,z,g⟩ := make r t a
    refine ⟨F,L,x::w,s,?_,by simp [l],?_,?_⟩
    · intro i m
      rcases List.mem_cons.mp m with rfl|p
      · exact u
      exact (q _ (o _ p)).1
    · intro i m
      rcases List.mem_cons.mp m with rfl|p
      · exact ⟨List.mem_cons.mpr (Or.inl (z i rfl).symm),a⟩
      exact ⟨List.mem_cons_of_mem _ (b i p).1,(b i p).2⟩
    intro A h c n d
    simp only [Sum,total,g A h c _ d,invariant r s q o h,f A h c _ d]

#print axioms realize
end Menus
end LiteralTest
end Envelope
