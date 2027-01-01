import BinarySharp
namespace Envelope
namespace Shallow
open Copies Binary Length Competition
variable {H G : Row} {I : Nat → Prop} {w v s : Word}
  {i j x y z n d B : Nat}

structure Two (I : Nat → Prop) (H : Row) : Prop where
  unit : UnitRows I H
  cap : ∀ x y, I x → Reach H x y → dist H x y ≤ 2
  antisymm : ∀ x y, I x → I y → Reach H x y → Reach H y x → x=y
  via : ∀ x y z, I x → I y → Reach H x y → Reach H y z → Reach H x z

theorem antichain (a : Flat I H) : Two I H :=
  ⟨a.diag,a.cap,fun x y l r f _ => a.separate x y l r f,
    fun x y _ l r f g => (a.separate x y l r f).symm ▸ g⟩

def bound (d : Nat) := max (2*d) (limit d)

theorem selfBest (a : Two I H) (h : I x) (g : I y) (r : Reach H x y) :
    Best H (x :: List.replicate 3 y) y (dist H x y) := by
  refine ⟨⟨_,0,(shortest r).1,repeated a.unit g 3,rfl⟩,?_⟩
  rintro i n ⟨k,m,p,t,e⟩
  by_cases f : y=i
  · subst i
    have := (shortest r).2 _ p
    unfold Before;omega
  have := penalty a.unit f 3 t
  have := a.cap _ _ h r
  left;omega

theorem visible (a : Two I H) (b : Two I G) (l : 4 ≤ n)
    (t : ExactTo I H G n) (h : I x) (g : I y) (r : Reach H x y) :
    Reach G x y ∧ dist G x y = dist H x y := by
  have o : Over I (x :: List.replicate 3 y) := by
    simp [Over,h,g]
  have e := (t _ o (by simp) (by simpa using l) _ _).mp (selfBest a h g r)
  obtain ⟨k,_,p,_,_⟩ := e.1
  have f : Reach G x y := ⟨k,p⟩
  exact ⟨f,(unique (selfBest b h g f) e).2⟩

theorem pivot (a : Two I H) (o : Over I w) (m : x ∈ w) (r : Common H w x)
    (f : Common H w i) (e : i ≠ x) : i ∉ w := by
  intro t
  exact e (a.antisymm _ _ (o _ t) (o _ m) (r i t) (f x m))

theorem regular (a : Two I H) (o : Over I w) (f : Common H w i) (e : i ∉ w)
    (x) (m : x ∈ w) : 1 ≤ dist H x i ∧ dist H x i ≤ 2 :=
  ⟨positive a.unit (f x m) (by rintro rfl;contradiction),a.cap x i (o x m) (f x m)⟩

theorem lift (a : Two I H) (o : Over I w) (m : x ∈ w) (r : Common H w x)
    (f : Reach H x i) : Common H w i :=
  fun y t => a.via _ _ _ (o y t) (o x m) (r y t) f

#print axioms visible
#print axioms lift

end Shallow
end Envelope
