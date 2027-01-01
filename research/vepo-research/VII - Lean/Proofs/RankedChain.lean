import RankedProbe
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

open Prune Attached Routed
variable {H : Row}

theorem enter (h : Bound I H B) (l : Late B E) (f : E.fresh x) (o : c<B) :
    Path E H x c n ↔ ∃ y∈E.parents x, ∃ r, Path E H y c r ∧ n=r+1 := by
  constructor
  · intro p
    cases p with
    | old v => exact ((sep h l).1 _ (h.row _ _ _ v).1 f).elim
    | self t => have := l _ t;omega
    | step _ m p => exact ⟨_,m,_,p,rfl⟩
  rintro ⟨_,m,_,p,rfl⟩
  exact .step f m p

theorem one (h : Bound I H B) (l : Late B E) (f : E.fresh x) (o : c<B)
    (w : E.parents x=[y]) (v : I y) :
    Path E H x c n ↔ ∃ r, H y c r ∧ n=r+1 := by
  rw [enter h l f o,w]
  simp [fromOld (sep h l) v]

theorem chain (h : Bound I H B) (ia : I a) (u : B≤T) (o : c<B) (j : d≤k) :
    Path (bridge a b T k) H (T+d+2) c n ↔ ∃ r, H a c r ∧ n=r+d+1 := by
  have l : Late B (bridge a b T k) := fun _ v => Nat.le_trans u v.1
  have f : (bridge a b T k).fresh (T+d+2) := by simp [bridge];omega
  induction d generalizing n with
  | zero =>
    rw [one h l f o (y:=a) (by simp [bridge];omega) ia]
  | succ d ih =>
    have w : (bridge a b T k).parents (T+d.succ+2)=[T+d+2] := by
      simp [bridge];grind
    have y : (bridge a b T k).fresh (T+d+2) := by simp [bridge];omega
    rw [enter h l f o,w]
    simp only [List.mem_singleton,exists_eq_left,ih (by omega) y]
    constructor
    · rintro ⟨_,⟨r,g,t⟩,e⟩
      exact ⟨r,g,by omega⟩
    rintro ⟨r,g,t⟩
    exact ⟨r+d+1,⟨r,g,rfl⟩,by omega⟩

#print axioms chain
end RankedFork
end Envelope
