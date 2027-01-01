import OneAncestor
namespace Envelope
namespace MaxKey
open Arms Copies
variable {H : Row} {I : Nat → Prop} {w u : Word} {b c k : Nat}

/-- Query substitution at a fixed history, including absence. -/
def Safe (H : Row) (I : Nat → Prop) (u : Word) :=
  ∀ w, Class H I u w → ∀ c, Picks H u c ↔ Picks H w c

def Pointwise (H : Row) (I : Nat → Prop) (u : Word) (b : Nat) :=
  ∀ x, Admits H I u x → Reach H x b ∧
    ∀ c, Common H u c → Reach H x c → dist H x b ≤ dist H x c

theorem winner (p : Picks H u b) :
    Safe H I u ↔ ∀ w, Class H I u w → Picks H w b := by
  refine ⟨fun h w a => (h w a b).mp p,?_⟩
  intro h w a c
  have q := h w a
  have eq {v : Word} {i j} (y : Picks H v i) (z : Picks H v j) : i=j := by
    obtain ⟨_,_,t⟩ := y
    obtain ⟨_,_,r⟩ := z
    exact (unique t r).1
  exact ⟨fun t => eq p t ▸ q,fun t => eq q t ▸ p⟩

theorem checkKey (cov : Covers H I u) (o : Over I u) (f : Free H u) (p : Picks H u b) :
    Safe H I u ↔ Pointwise H I u b := by
  rw [winner p]
  constructor
  · intro all x a
    have ok (j : Nat) : Picks H (u++List.replicate j x) b :=
      all _ (extendMax f o (fun y h => (List.mem_replicate.mp h).2.symm ▸ a))
    refine ⟨Classical.byContradiction (fun t =>
      (onePrice p (by decide : 0 < 1)).mpr (.inl t) (ok 1)),?_⟩
    intro c h g
    apply Nat.le_of_not_gt
    intro gt
    have t : 1 ≤ gain H b c x := by unfold gain;omega
    have up := Nat.mul_le_mul_left (need H u b c) t
    rw [Nat.mul_one] at up
    exact (onePrice p (positive p h)).mpr (.inr ⟨c,h,g,up⟩) (ok _)
  intro point w y
  apply Classical.byContradiction
  intro no
  have pos : 0 < w.length := by
    have := (members y).length_le
    have := p.1
    omega
  have fail : Break H I u b w.length := ⟨w,y,by omega,no⟩
  obtain ⟨x,a,t⟩ := (compress cov o f p).mp fail
  obtain ⟨g,r⟩ := point x a
  obtain ⟨c,h,m,l⟩ := ((onePrice p pos).mp t).resolve_left (by exact fun z => z g)
  have e : gain H b c x = 0 := Nat.sub_eq_zero_of_le (r c h m)
  have := positive p h
  rw [e,Nat.mul_zero] at l
  omega

theorem allVisible (s : Strict H I) (o : Over I u) (f : Free H u) (p : Picks H u b)
    (unit : UnitRows I H) (vis : ∀ c, Common H u c → I c) :
    Safe H I u ↔ (∀ c, Common H u c → c=b) ∧
      ∀ x ∈ u, ∀ y, I y → Reach H x y → Reach H y b := by
  rw [checkKey (covers s u) o f p]
  constructor
  · intro point
    constructor
    · intro c h
      obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil u (by
        have := p.1;intro e;subst u;simp at this)
      obtain ⟨r,l⟩ := point c (ancestor s o f m (vis c h) (h x m))
      have g := unit.refl c (vis c h)
      have t := l c h ⟨_,g⟩
      have a := (shortest (H:=H) (x:=c) (c:=c) ⟨_,g⟩).2 _ g
      have eq : dist H c b = 0 := by omega
      exact unit.zero _ _ (eq ▸ (shortest r).1)
    exact fun x m y g h => (point y (ancestor s o f m g h)).1
  rintro ⟨only,all⟩ x a
  refine ⟨?_,fun c h _ => by rw [only c h];exact Nat.le_refl _⟩
  rcases a.2.1 with m|⟨y,g,_,t⟩
  · exact ((pick p.1).mp p).1 x m
  exact all y g x a.1 t

theorem emptyAnswer (len : 2 ≤ u.length) (no : ¬ ∃ c, Picks H u c) : Safe H I u := by
  intro w a c
  refine ⟨fun p => False.elim (no ⟨_,p⟩),fun p => ?_⟩
  have h := ((pick p.1).mp p).1
  have g : Common H u c := fun x m => h x ((members a).subset m)
  obtain ⟨i,_,t⟩ := attain (realize g)
  exact False.elim (no ⟨i,len,_,t⟩)

#print axioms checkKey
#print axioms allVisible
#print axioms emptyAnswer
end MaxKey
end Envelope
