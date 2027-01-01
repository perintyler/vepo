import ExactReach
namespace Envelope
namespace Leaves
namespace Mono
open Prune
def V (x : Nat) := x=1 ∨ x=2
def H : Row := fun x c n => V x ∧ ((x=c ∧ n=0) ∨ (x=1 ∧ c=2 ∧ n=1))
def G : Row := fun x c n => V x ∧ ((x=c ∧ n=0) ∨ (c=0 ∧ n=1))
def black : Paint := fun _ => false

theorem hb : Bound V H 3 := by
  constructor
  · unfold V; intros; omega
  · rintro x c n ⟨a,b⟩
    exact ⟨a,by unfold V at a; omega⟩

theorem gb : Bound V G 3 := by
  constructor
  · unfold V; intros; omega
  · rintro x c n ⟨a,b⟩
    exact ⟨a,by unfold V at a; omega⟩

theorem mismatch : ¬ ReachEq V H G := by
  intro e
  obtain ⟨n,_,a⟩ := (e 1 2 (Or.inl rfl) (Or.inr rfl)).mp
    ⟨1,Or.inl rfl,Or.inr ⟨rfl,rfl,rfl⟩⟩
  omega

theorem masked {k} {permit : Paint → Prop} (cap : 1 ≤ k) (nonempty : ∃ f, permit f) :
    ¬ Suite V 3 k H G black black permit maxima := by
  intro s
  have dh : ∀ y, V y → Reach H y y := fun y m => ⟨0,m,Or.inl ⟨rfl,rfl⟩⟩
  have dg : ∀ y, V y → Reach G y y := fun y m => ⟨0,m,Or.inl ⟨rfl,rfl⟩⟩
  exact mismatch (((exactCriterion hb gb cap dh dg nonempty).mp s).2)

def Sink (J : Row) (c : Nat) := ∀ x, V x → Reach J x c

theorem hs : Sink H 2 := by
  rintro _ (rfl|rfl)
  · exact ⟨1,Or.inl rfl,Or.inr ⟨rfl,rfl,rfl⟩⟩
  · exact ⟨0,Or.inr rfl,Or.inl ⟨rfl,rfl⟩⟩

theorem gs : Sink G 0 := fun _ m => ⟨1,m,Or.inr ⟨rfl,rfl⟩⟩

theorem total {L : Row} {c : Nat} {w : Word} (t : Sink L c) (o : Over V w) :
    ∃ n, Sum L w c n := by
    induction w with
    | nil => exact ⟨0,rfl⟩
    | cons x xs ih =>
      obtain ⟨i,a⟩ := t x (o _ (by simp))
      obtain ⟨j,u⟩ := ih (fun y r => o y (by simp [r]))
      exact ⟨i+j,i,j,a,u,rfl⟩

theorem pureSide {J L : Row} {c : Nat} {w : Word}
    (h : Bound V J 3) (g : Bound V L 3) (t : Sink L c) (o : Over V w)
    (f : Paint) {b} (s : See J w (tint 3 black f) b) : See L w (tint 3 black f) b := by
  obtain ⟨d,⟨l,m,z⟩,e⟩ := s
  obtain ⟨_,u⟩ := total t o
  obtain ⟨i,j,v⟩ := attain u
  refine ⟨i,⟨l,j,v⟩,?_⟩
  cases w with
  | nil => simp at l
  | cons x xs =>
    obtain ⟨_,_,r,_⟩ := z.1
    obtain ⟨_,_,a,_⟩ := v.1
    simpa [tint,(h.row _ _ _ r).2,(g.row _ _ _ a).2,black] using e

theorem unaryBlind :
    Suite V 3 1 H G black black (fun _ => True) raw ∧
    ¬ Suite V 3 1 H G black black (fun _ => True) maxima := by
  refine ⟨?_,masked (by decide) ⟨black,trivial⟩⟩
  intro E _ l k f _ w _ b
  have r : PureColor V H G (tint 3 black f) (tint 3 black f) :=
    fun _ o _ => ⟨pureSide hb gb gs o f,pureSide gb hb hs o f⟩
  exact ⟨unaryForward k (sep hb l) (sep gb l) (fun _ _ => rfl) r,
    unaryForward k (sep gb l) (sep hb l) (fun _ _ => rfl) (fun v o c => (r v o c).symm)⟩

theorem dark {E : Extension} {J L : Row} {c : Nat} {w : Word}
    (s : Separate V J E) (t : Sink L c) {b}
    (a : See (Path E J) w black b) : See (Path E L) w black b := by
  obtain ⟨d,⟨l,n,z⟩,rfl⟩ := a
  by_cases f : E.fresh d
  · obtain ⟨i,j,b⟩ := attain (freshSum (G:=L) s f z.1)
    exact ⟨i,⟨l,j,b⟩,rfl⟩
  obtain ⟨v,u,_,o,_,lift,_⟩ := splitSum s f z.1
  obtain ⟨_,q⟩ := total t o
  obtain ⟨i,j,b⟩ := attain (lift L c _ q)
  exact ⟨i,⟨l,j,b⟩,rfl⟩

theorem paletteBlind (k : Nat) (cap : 1 ≤ k) :
    Suite V 3 k H G black black (· = black) raw ∧
    ¬ Suite V 3 k H G black black (· = black) maxima := by
  refine ⟨?_,masked cap ⟨black,rfl⟩⟩
  intro E _ l _ f e w _ b
  change f=black at e
  subst f
  have eq : tint 3 black black = black := by funext x; simp [tint]
  rw [eq]
  exact ⟨dark (sep hb l) gs,dark (sep gb l) hs⟩

#print axioms unaryBlind
#print axioms paletteBlind
end Mono
end Leaves
end Envelope
