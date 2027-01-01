import PrefixPrice
namespace Envelope
namespace Prefix
open Copies MaxKey
variable {I : Nat → Prop} {H : Row} {u v : Word} {x y c B n k : Nat}

def empty : Extension where
  fresh _ := False
  parents _ := []

theorem emptyLegal (I : Nat → Prop) : Legal I empty ∧ Small n empty := by
  refine ⟨⟨⟨0,fun _ h => False.elim h⟩,id,fun _ h => False.elim h⟩,?_,?_⟩
  · exact ⟨[],Nat.zero_le _,fun _ h => False.elim h⟩
  exact fun _ h => False.elim h

theorem emptyApart (h : Bound I H B) : Separate I H empty :=
  ⟨fun _ _ => id,fun _ _ _ a => ⟨(h.row _ _ _ a).1,id⟩⟩

theorem bare : Path empty H = H := by
  funext i j k
  apply propext
  refine ⟨fun a => ?_,Path.old⟩
  cases a with
  | old h => exact h
  | self h | step h => exact False.elim h

theorem repeatWin (r : UnitRows I H) (i : I x) (l : 2 ≤ u.length)
    (a : Common H u x) :
    Picks H (u++List.replicate (cost H u x+1) x) x := by
  have e := (shortest (show Reach H x x from ⟨_,r.refl x i⟩)).2 _ (r.refl x i)
  have h : dist H x x=0 := by omega
  rw [pick (by simp;omega)]
  refine ⟨join.mpr ⟨a,?_⟩,?_⟩
  · intro y m
    obtain ⟨_,rfl⟩ := List.mem_replicate.mp m
    exact ⟨_,r.refl _ i⟩
  intro c b
  by_cases g : x=c
  · subst c
    exact .inr ⟨rfl,Nat.le_refl _⟩
  have w := (join.mp b).2 x (by simp)
  have pos : 1 ≤ dist H x c := by
    by_cases z : dist H x c=0
    · exact False.elim (g (r.zero _ _ (z ▸ (shortest w).1)))
    omega
  have lo := Nat.mul_le_mul_left (cost H u x+1) pos
  rw [Nat.mul_one] at lo
  rw [added,added,many,many,h,Nat.mul_zero]
  exact .inl (by omega)

theorem rawBare (h : Bound I H B) (t : Raw H I u v (Small n)) {w : Word}
    (o : Over I w) (c : Nat) : Picks H (u++w) c ↔ Picks H (v++w) c := by
  have z := t _ (emptyLegal (n:=n) I).1 (emptyApart h) (emptyLegal I).2 w
    (fun _ m => .inl (o _ m)) c
  rwa [bare] at z

theorem recoverOne (h : Bound I H B) (r : UnitRows I H) (l : 2 ≤ u.length)
    (t : Raw H I u v (Small n)) (a : Common H u x) (i : I x) : Common H v x := by
  have p := repeatWin r i l a
  have z := (rawBare h t (w:=List.replicate (cost H u x+1) x)
    (by simp [Over,i]) x).mp p
  exact (join.mp ((pick z.1).mp z).1).1

theorem sameNeed (h : Bound I H B) (r : UnitRows I H) (a : Over I u) (b : Over I v)
    (t : Raw H I u v (Small 2)) (i : I x) (j : I y)
    (p : Picks H u x) (q : Picks H v x) (s : Common H u y) (g : Common H v y) :
    cost H u x + cost H v y = cost H v x + cost H u y := by
  by_cases e : x=y
  · subst y;omega
  have tests (k : Nat) : k < need H u x y ↔ k < need H v x y := by
    let n := cost H u x + cost H v x + 2*k + 1
    have o : Over (fun z => I z ∨ (pair B x y).fresh z) (suffix B n k) := by
      intro z m
      right
      rcases List.mem_append.mp m with l|l
      · exact .inl (List.mem_replicate.mp l).2
      exact .inr (List.mem_replicate.mp l).2
    rw [← boundary h r i j e a p s (by unfold n;omega : cost H u x + 2*k < n),
        ← boundary h r i j e b q g (by unfold n;omega : cost H v x + 2*k < n)]
    exact t _ (allowed i j B).1 (separate h x y) (allowed i j B).2 _ o x
  have u1 := tests (need H u x y)
  have v1 := tests (need H v x y)
  have pos := positive p s
  have more := positive q g
  unfold need at u1 v1 pos more
  omega

theorem recover (h : Bound I H B) (r : UnitRows I H) (a : Over I u) (b : Over I v)
    (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (vis : ∀ x, Common H u x → I x) (see : ∀ x, Common H v x → I x)
    (t : Raw H I u v (Small 2)) : Relative H u v := by
  have rev : Raw H I v u (Small 2) := fun E z s f w o c => (t E z s f w o c).symm
  have eq (x : Nat) : Common H u x ↔ Common H v x :=
    ⟨fun m => recoverOne h r l t m (vis x m),fun m => recoverOne h r g rev m (see x m)⟩
  refine ⟨eq,?_⟩
  intro i j ci cj
  obtain ⟨x,n,d⟩ := attain (realize ci)
  have p : Picks H u x := ⟨l,n,d⟩
  have q : Picks H v x := by
    simpa using (rawBare h t (w:=[]) (by simp [Over]) x).mp (by simpa using p)
  have ix := vis x (common d.1)
  have u1 := sameNeed h r a b t ix (vis i ci) p q ci ((eq _).mp ci)
  have v1 := sameNeed h r a b t ix (vis j cj) p q cj ((eq _).mp cj)
  omega

#print axioms recover
end Prefix
end Envelope
