import Offset
namespace Envelope
namespace Leaves
open Prune

def tint (B : Nat) (p f : Paint) : Paint := fun x => if x < B then p x else f x

def raw (_ : Row) (w : Word) := w

def Suite (I : Nat → Prop) (B k : Nat) (H G : Row) (p q : Paint)
    (permit : Paint → Prop) (reduce : Row → Word → Word) :=
  ∀ E, Legal I E → Late B E → Narrow E k → ∀ f, permit f →
    ∀ w, Over (Vis I E) w → ∀ b,
      See (Path E H) (reduce (Path E H) w) (tint B p f) b ↔
      See (Path E G) (reduce (Path E G) w) (tint B q f) b

variable {I : Nat → Prop} {B K k : Nat} {H G : Row} {p q : Paint}
  {permit : Paint → Prop} {E : Extension} {w : Word} {x y : Nat}

theorem witness (r : Room I E B K) (h : Bound I H B) (o : Over (Vis I E) w)
    (p : Paint) (b : Bool) :
    See (Path (grow E K w) H) (maxima (Path (grow E K w) H) (tips K w)) p b ↔
      See (Path E H) w p b := by
  rw [stable r h o]
  exact exists_congr fun _ => and_congr_left fun _ => picks r h o

theorem recoverRaw (h : Bound I H B) (g : Bound I G B) (cap : 1 ≤ k)
    (s : Suite I B k H G p q permit maxima) : Suite I B k H G p q permit raw := by
  intro E l a d f u w o b
  obtain ⟨m,t⟩ := l.1
  have r : Room I E B (max B m) :=
    ⟨l,a,by omega,fun x hx => Nat.lt_of_lt_of_le (t x hx) (by omega)⟩
  have vis : Over (Vis I (grow E (max B m) w)) (tips (max B m) w) := by
    intro x e
    obtain ⟨i,hi,rfl⟩ := index.mp e
    exact Or.inr (Or.inr (by omega))
  have j := s _ (legalGrow r o) (lateGrow r) (narrowGrow r d cap) f u _ vis b
  rwa [witness r h o,witness r g o] at j

theorem thinProbe {s a : Nat} (cap : 2 ≤ k) : Narrow (probe I B s a) k := by
  intro x _
  simp only [probe]
  grind

/-- A single allowed paint suffices for this orientation and destination. -/
theorem detectColor (h : Bound I H B) (g : Bound I G B) (cap : 2 ≤ k)
    (rh : UnitRows I H) (rg : UnitRows I G)
    (s : Suite I B k H G p q permit raw)
    (ix : I x) (iy : I y) (marker : ∃ f, permit f ∧ f B ≠ p y)
    (reach : Reach H x y) : Reach G x y := by
  obtain ⟨n,t⟩ := reach
  obtain ⟨f,u,diff⟩ := marker
  let v := List.replicate (n+1) y
  have o : Over I v := by
    intro z m
    have e := (List.mem_replicate.mp m).2
    exact e.symm ▸ iy
  have ne : v ≠ [] := by simp [v]
  have lt := h.visible y iy
  have a : Sum H (x::v) y n := ⟨n,0,t,repeated rh iy _,rfl⟩
  obtain ⟨_,m,b⟩ := detect rh iy t
  have lm := b.2 _ _ a
  have win := (threshold (s:=n) h ix o ne lt).mpr ⟨m,b,by unfold Before at lm; omega⟩
  have vis : Over (Vis I (probe I B n x)) (test B n v) := by
    intro z e
    right
    simp only [test,List.mem_cons,List.mem_map] at e
    rcases e with rfl|⟨i,hv,rfl⟩
    · exact Or.inl (by omega)
    · exact Or.inr ⟨i,o _ hv,rfl⟩
  obtain ⟨c,pick,painted⟩ := (s _ (lawful h ix) (fun _ a => high a)
    (thinProbe cap) f u _ vis (p y)).mp ⟨y,win,by simp [tint,lt]⟩
  have small : c < B := by
    obtain ⟨_,_,r,_⟩ := pick
    rcases (probeSum g ix o ne).mp r with ⟨e,_⟩|z
    · rw [e] at painted
      exact False.elim (diff (by simpa [tint] using painted))
    · exact z.1
  obtain ⟨j,⟨⟨a,b',z,r,e⟩,_⟩,l⟩ := (threshold g ix o ne small).mp pick
  by_cases eq : y=c
  · exact ⟨a,eq.symm ▸ z⟩
  have := penalty rg eq _ r
  omega

def Contrast (B : Nat) (I : Nat → Prop) (p : Paint) (permit : Paint → Prop) :=
  ∀ y, I y → ∃ f, permit f ∧ f B ≠ p y

theorem pass (s : Separate I H E)
    (t : ∀ x y, I x → I y → Reach H x y → Reach G x y)
    (v : Vis I E y) (a : Reach (Path E H) x y) : Reach (Path E G) x y := by
  obtain ⟨n,u⟩ := a
  induction u with
  | old h =>
    obtain ⟨ix,ny⟩ := s.2 _ _ _ h
    obtain ⟨m,p⟩ := t _ _ ix (Or.resolve_right v ny) ⟨_,h⟩
    exact ⟨m,.old p⟩
  | self f => exact ⟨_,.self f⟩
  | step f a _ ih =>
    obtain ⟨m,b⟩ := ih v
    exact ⟨_,.step f a b⟩

def ReachEq (I : Nat → Prop) (H G : Row) :=
  ∀ x y, I x → I y → (Reach H x y ↔ Reach G x y)

theorem reduceWith (h : Bound I H B) (g : Bound I G B)
    (e : ReachEq I H G) (s : Suite I B k H G p q permit raw) :
    Suite I B k H G p q permit maxima := by
  intro E l a d f u w o b
  have same : maxima (Path E H) w = maxima (Path E G) w := by
    apply List.filter_congr
    intro y m
    have v := o y (List.mem_eraseDups.mp m)
    have r : ∀ x, Reach (Path E H) x y ↔ Reach (Path E G) x y :=
      fun _ => ⟨pass (sep h a) (fun x y i j => (e x y i j).mp) v,
        pass (sep g a) (fun x y i j => (e x y i j).mpr) v⟩
    apply Bool.eq_iff_iff.mpr
    simp only [decide_eq_true_eq,r]
  rw [same]
  apply s _ l a d f u _ _ b
  intro z m
  exact o z (List.mem_eraseDups.mp (List.mem_filter.mp m).1)

theorem equivalent (h : Bound I H B) (g : Bound I G B) (cap : 2 ≤ k)
    (rh : UnitRows I H) (rg : UnitRows I G)
    (a : Contrast B I p permit) (b : Contrast B I q permit) :
    Suite I B k H G p q permit maxima ↔ Suite I B k H G p q permit raw := by
  refine ⟨recoverRaw h g (by omega),fun s => reduceWith h g ?_ s⟩
  have rev : Suite I B k G H q p permit raw :=
    fun E l d k f u w o c => (s E l d k f u w o c).symm
  intro x y i j
  exact ⟨detectColor h g cap rh rg s i j (a y j),detectColor g h cap rg rh rev i j (b y j)⟩

#print axioms recoverRaw
#print axioms detectColor
#print axioms equivalent
end Leaves
end Envelope
