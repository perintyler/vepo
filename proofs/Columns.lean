import Observer
namespace Envelope
variable {I K : Nat → Prop} {H : Row} {w : Word} {c n : Nat} {E : Extension}

def Needed (I : Nat → Prop) (H : Row) (c : Nat) :=
  ∃ w, Over I w ∧ Picks H w c

def retain (K : Nat → Prop) (H : Row) : Row := fun x c n => K c ∧ H x c n

theorem kept (ne : w ≠ []) :
    Sum (retain K H) w c n ↔ K c ∧ Sum H w c n := by
  induction w generalizing n with
  | nil => contradiction
  | cons x xs ih =>
    by_cases e : xs = []
    · subst xs
      simp only [Sum,retain]; grind
    simp only [Sum, ih e, retain]
    grind

/-- Exact minimality among masks of comparison columns, for a fixed family
    of requests. A separate reachability index may still be used for maxima. -/
theorem minimal (F : Word → Prop) :
    (∀ w, F w → 2 ≤ w.length → Exact H (retain K H) w) ↔
    (∀ w, F w → ∀ c, Picks H w c → K c) := by
  constructor
  · rintro eq v f d ⟨l,k,b⟩
    exact ((kept (by intro e; simp [e] at l)).mp ((eq v f l d k).mp b).1).1
  · intro cover v f l d k
    have ne : v ≠ [] := by intro e; simp [e] at l
    constructor
    · intro b
      exact ⟨(kept ne).mpr ⟨cover v f d ⟨l,k,b⟩,b.1⟩,
        fun i m s => b.2 i m ((kept ne).mp s).2⟩
    · intro b
      refine ⟨((kept ne).mp b.1).2,fun i m s => ?_⟩
      obtain ⟨j,r,t⟩ := attain s
      have a := b.2 j r ((kept ne).mpr ⟨cover v f j ⟨l,r,t⟩,t.1⟩)
      have z := t.2 _ _ s
      unfold Before at *
      omega

theorem project (sep : Separate I H E) (candidates : ∀ i, Needed I H i → K i)
    (len : 2 ≤ w.length) :
    Exact (Path E H) (retain (fun i => E.fresh i ∨ K i) (Path E H)) w := by
  refine (minimal (fun _ => True)).mpr ?_ w trivial len
  intro v _ d win
  by_cases f : E.fresh d
  · exact Or.inl f
  obtain ⟨u,o,_,t⟩ := exposed sep f win
  exact Or.inr (candidates d ⟨u,o,t⟩)

theorem indispensable :
    Pure I H (retain K H) ↔ ∀ i, Needed I H i → K i := by
  rw [Pure, minimal (Over I)]
  exact ⟨fun p i ⟨v,o,t⟩ => p v o i t,fun p v o i t => p i ⟨v,o,t⟩⟩

#print axioms minimal
#print axioms project
#print axioms indispensable
end Envelope
