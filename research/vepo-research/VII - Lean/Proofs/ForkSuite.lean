import ForkFirst
namespace Envelope
namespace ForkClass
open RankedFork AuditWalk KeepTrial
variable {ids w : Word} {es : Edges} {I : Nat → Prop} {H G : Row} {a b x y c d i B k m n : Nat}

def outcome (es : Edges) (w : Word) := choose (WalkLayers.book es w) w

theorem outcomeLaw (o : Over (visible ids) w) (t : 2≤w.length) :
    outcome es w=some (c,n) ↔ Best (expose ids es) w c n := by
  rw [outcome,chooseLaw WalkLayers.audited,and_iff_right t]
  simp only [Best,Panel.restrict o]

def mismatch (ids : Word) (es : Edges) (B i : Nat) (w : Word) :=
  decide (outcome es w ≠ outcome (graph ids B i) w)

theorem check (v : World (visible ids) B i) (o : Over (visible ids) w) (t : 2≤w.length) :
    mismatch ids es B i w=true ↔ ¬Exact (expose ids es) (row (visible ids) B i) w := by
  rw [mismatch,decide_eq_true_eq,←model v]
  apply not_congr
  constructor
  · intro a c n
    rw [←outcomeLaw o t,←outcomeLaw o t,a]
  intro p
  have a : ∀ c n, outcome es w=some (c,n) ↔ outcome (graph ids B i) w=some (c,n) :=
    fun c n => by rw [outcomeLaw o t,outcomeLaw o t,p]
  cases h : outcome es w with
  | none =>
    cases g : outcome (graph ids B i) w with
    | none => rfl
    | some z =>
      obtain ⟨c,n⟩ := z
      rw [h] at a
      exact False.elim (by simpa using (a c n).mpr g)
  | some z =>
    obtain ⟨c,n⟩ := z
    exact ((a c n).mp h).symm

def suite (ids : Word) (k : Nat) :=
  ids.flatMap fun x => (ids.filter (· != x)).map fun y => probe x y k

theorem listed : w∈suite ids k ↔ ∃ x∈ids, ∃ y∈ids, x≠y ∧ probe x y k=w := by
  simp [suite]
  grind

theorem allProbes (m : Many I) (v : World I B i) (r : UnitRows I H) (t : 2≤k)
    (f : ∀ x y, I x → I y → x≠y → Exact H (row I B i) (probe x y k)) :
    Through I H (row I B i) k := by
  rcases Nat.eq_or_lt_of_le v.1 with e|s
  · subst i
    apply (flatCase r t).mpr
    rintro x y u z d c ⟨a,h⟩ ⟨b,g⟩
    have q : ∀ j∈List.replicate (k-1) y, H j c b := by
      intro j jv
      rw [(List.mem_replicate.mp jv).2]
      exact g
    have p : ∃ n, Sum H (probe x y k) c n := ⟨_,a,_,h,flat q,rfl⟩
    obtain ⟨_,l⟩ := p
    obtain ⟨j,n,best⟩ := attain l
    exact missing empty (ports t u z) (both t d) ((f x y u z d j n).mp best).1
  apply (sparse r m v.2 s t).mpr
  intro x y u z d
  have q := modelWins v.2 s (ports t u z) (both t d)
  rw [size t] at q
  exact (f x y u z d _ _).mpr q

#print axioms check
#print axioms allProbes
end ForkClass
end Envelope
