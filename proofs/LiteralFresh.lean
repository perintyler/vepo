import LiteralClose
namespace Envelope
namespace LiteralTest
open Duel Leaves
variable {I : Nat → Prop} {E : Extension} {H G : Row} {B s a x c n : Nat} {w : Word}

def FreshOnly (I : Nat → Prop) (H G : Row) :=
  ∀ E, Legal I E → Separate I H E → Separate I G E →
    ∀ w, Over E.fresh w → ∀ c, Picks (Literal I E H) w c ↔ Picks (Literal I E G) w c

theorem belowClosed (h : Bound I H B) (g : Bound I G B) (tr : FreshOnly I H G)
    (ia : I a) (o : Over I w) (ne : w ≠ []) (lt : c < B) :
    (∃ m, Best (closed I H) (a::w) c m ∧ m ≤ s) ↔
    (∃ m, Best (closed I G) (a::w) c m ∧ m ≤ s) := by
  have f : Over (probe I B s a).fresh (test B s w) := by
    intro z m
    simp only [test,List.mem_cons,List.mem_map] at m
    rcases m with rfl|⟨y,my,rfl⟩
    · exact Or.inl (by omega)
    exact Or.inr ⟨y,o _ my,rfl⟩
  rw [← threshold (bound h) ia o ne lt,← threshold (bound g) ia o ne lt,
    ← picks f,← picks f]
  exact tr _ (lawful h ia) (apart h) (apart g) _ f c

theorem recoverClosed (h : Bound I H B) (g : Bound I G B) (tr : FreshOnly I H G)
    (o : Over I w) (l : 2≤w.length) (win : Best (closed I H) w c n) :
    Best (closed I G) w c n := by
  cases w with
  | nil => simp at l
  | cons a w =>
    have i := o a (by simp)
    have t : Over I w := fun _ d => o _ (by simp [d])
    have b : w≠[] := by intro u; simp [u] at l
    have j : c<B := by
      obtain ⟨_,_,p,_,_⟩ := win.1
      exact ((bound h).row _ _ _ p).2
    obtain ⟨m,r,y⟩ := (belowClosed (s:=n) h g tr i t b j).mp ⟨n,win,by omega⟩
    obtain ⟨k,d,u⟩ := (belowClosed (s:=m) h g tr i t b j).mpr ⟨m,r,by omega⟩
    have := win.2 _ _ d.1
    unfold Before at this
    rwa [show n=m by omega]

theorem allFresh (h : Bound I H B) (g : Bound I G B) :
    FreshOnly I H G ↔ Pure I (closed I H) (closed I G) := by
  constructor
  · intro tr v o l i k
    have r : FreshOnly I G H := fun E a b d u p c => (tr E a d b u p c).symm
    exact ⟨recoverClosed h g tr o l,recoverClosed g h r o l⟩
  intro eq E _ a b v z i
  rw [picks z,picks z]
  exact and_congr_right fun len => exists_congr fun k =>
    extend (separated a) (separated b) eq len i k

#print axioms allFresh
end LiteralTest
end Envelope
