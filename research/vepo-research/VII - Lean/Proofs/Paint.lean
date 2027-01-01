import Prune
namespace Envelope
namespace Prune
abbrev Paint := Nat → Bool
def See (H : Row) (w : Word) (p : Paint) (b : Bool) :=
  ∃ c, Picks H w c ∧ p c = b

def Agree (H G : Row) (w : Word) (p q : Paint) :=
  ∀ b, See H w p b ↔ See G w q b

def Narrow (E : Extension) (k : Nat) := ∀ x, E.fresh x → (E.parents x).length ≤ k

/-- The two paintings are total. Values at unused vertices do not matter.
    The permission predicate depends on fresh IDs but not parent lists. -/
def Tests (I : Nat → Prop) (H G : Row) (p q : Paint)
    (allow : (Nat → Prop) → Prop) (restriction : Extension → Prop) :=
  ∀ E, Legal I E → Separate I H E → Separate I G E →
    allow E.fresh → restriction E → ∀ w, Over (fun x => I x ∨ E.fresh x) w →
      Agree (Path E H) (Path E G) w p q

variable {I : Nat → Prop} {E F : Extension} {H G : Row} {w : Word}
  {p q : Paint} {allow : (Nat → Prop) → Prop}

theorem image (h : Exact H G w) (p : Paint) (b : Bool) :
    See H w p b ↔ See G w p b :=
  exists_congr fun c => and_congr_left fun _ =>
    and_congr_right fun _ => exists_congr fun n => h c n

theorem two (E : Extension) (H G : Row) (w : Word) :
    ∃ F, Sub F E ∧ Narrow F 2 ∧
      Exact (Path E H) (Path F H) w ∧ Exact (Path E G) (Path F G) w := by
  obtain ⟨F,s,b,h⟩ := compress E [(H,w),(G,w)]
  exact ⟨F,s,fun x _ => b x,h (H,w) (by simp),h (G,w) (by simp)⟩

theorem separate (s : Sub F E) (h : Separate I H E) : Separate I H F := by
  unfold Separate
  rwa [s.same]

theorem binary : Tests I H G p q allow (fun _ => True) ↔
    Tests I H G p q allow (fun E => Narrow E 2) := by
  constructor
  · exact fun t E l a b h _ => t E l a b h trivial
  intro t E l a b h _ w o color
  obtain ⟨F,s,k,u,v⟩ := two E H G w
  rw [image u,image v]
  exact t F (legal s l) (separate s a) (separate s b) (by rwa [s.same]) k
    w (by rwa [s.same]) color

#print axioms binary
end Prune
end Envelope
