import WitnessBits
namespace Resident.Trap

def fit (s : Bag Row) :=
  ¬ (s 0 ∧ s 1 ∧ s 2) ∧ ¬ (s 0 ∧ s 1 ∧ s 3) ∧
  ¬ (s 0 ∧ s 2 ∧ s 3) ∧ ¬ (s 1 ∧ s 2 ∧ s 3)

theorem cap : Closed fit := by
  intro x y h f
  unfold fit at *
  have := h 0
  have := h 1
  have := h 2
  have := h 3
  grind

theorem localMax :
    (∃ s, fit s ∧ valid 0 s ∧ valid 1 s) ∧
    ¬ ∃ s, fit s ∧ valid 0 s ∧ valid 1 s ∧ valid 2 s := by
  constructor
  · let s : Bag Row := fun r => r=0 ∨ r=1
    exact ⟨s,by simp [fit,s],(shape s).1.mpr (.inl rfl),(shape s).2.1.mpr (.inl (.inr rfl))⟩
  · rintro ⟨s,f,a,_,p⟩
    exact f.2.2.1 ⟨(shape s).1.mp a,(shape s).2.2.1.mp p⟩

theorem blocked {k : Nat} {B : Nat → Bag Row} {t : Fin 4 → Nat}
    {A : Fin 4 → Bag Row} (c : Convex k B) (f : ∀ i, i < k → fit (B i))
    (v : ∀ q, valid q (A q)) (h : Index k t) (a : ∀ q r, A q r → B (t q) r) :
    t 0 < t 1 ∧ t 2 < t 3 ∧ 3 ≤ k := by
  have x := a 0 0 ((shape _).1.mp (v 0))
  have ⟨u,w⟩ := (shape _).2.2.1.mp (v 2)
  have y := a 2 2 u
  have z := a 2 3 w
  have b := a 3 1 ((shape _).2.2.2.mp (v 3))
  have l := h.2 0 1 (by decide)
  have m := h.2 1 2 (by decide)
  have r := h.2 2 3 (by decide)
  have fin := h.1 3
  have no : ¬ B (t 2) 1 := fun e => (f _ (h.1 2)).2.2.2 ⟨e,y,z⟩
  have neq : t 2 ≠ t 3 := fun e => no (e.symm ▸ b)
  have dif : t 0 ≠ t 1 := by
    intro e
    rcases (shape _).2.1.mp (v 1) with b'|⟨j,o⟩
    · exact no (c _ _ _ m r fin _ (a 1 1 b') b)
    · exact (f _ (h.1 1)).2.2.1 ⟨e ▸ x,a 1 2 j,a 1 3 o⟩
  omega

def stock (i : Nat) : Bag Row := fun r =>
  (i=0 ∧ r=0) ∨ (i=1 ∧ (r=2 ∨ r=3)) ∨ (2≤i ∧ r=1)

def assign (q : Fin 4) := if q=0 then 0 else if q=3 then 2 else 1

theorem possible : attainable legal zero tests fit 3 := by
  have good : ∀ q, valid q (stock (assign q)) := by
    intro q
    have : q=0 ∨ q=1 ∨ q=2 ∨ q=3 := by omega
    rcases this with rfl|rfl|rfl|rfl
    · exact (shape _).1.mpr (by simp [stock,assign])
    · exact (shape _).2.1.mpr (by simp [stock,assign])
    · exact (shape _).2.2.1.mpr (by simp [stock,assign])
    · exact (shape _).2.2.2.mpr (by simp [stock,assign])
  refine ⟨stock,?_,?_,fun q => stock (assign q),good,assign,?_,?_,fun _ _ a => a⟩
  · unfold Convex
    intros
    grind [stock]
  · intro i _
    grind [fit,stock]
  · intro q
    unfold assign
    split <;> try split
    all_goals omega
  · intro p q l
    unfold assign
    split <;> split <;> repeat' first | omega | split

theorem threshold : attainable legal zero tests fit 3 ∧ ¬ attainable legal zero tests fit 2 := by
  refine ⟨possible,?_⟩
  rintro ⟨B,c,f,A,v,t,b,m,a⟩
  have := (blocked c f v ⟨b,m⟩ a).2.2
  omega

#print axioms localMax
#print axioms blocked
#print axioms threshold
end Resident.Trap
