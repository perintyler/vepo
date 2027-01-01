import Shared
namespace Shared
variable {X Q D : Type}
inductive Status (D : Type)
  | ready
  | failed (d : D)

inductive Answer (D : Type)
  | verdict (p : Prop)
  | refused (d : D)

def emit (tag : Status D) (p : Prop) : Answer D :=
  match tag with
  | .ready => .verdict p
  | .failed d => .refused d

def Active (requests : Q → Mask X) (schedule : Q → Status D) : Family X :=
  fun t => ∃ q, schedule q = .ready ∧ requests q = t

abbrev State (X Q D : Type) := Mask X × (Q → Status D)

def obs (req : Q → Mask X) (a : State X Q D) (q : Q) :=
  emit (a.2 q) (Sub (req q) a.1)

def key (req : Q → Mask X) (a : State X Q D) :=
  (a.2,Key (Active req a.2) a.1)

theorem tagged (req : Q → Mask X) (a b : State X Q D) :
    Vepo.Agree (obs req) a b ↔ key req a = key req b := by
  obtain ⟨g,u⟩ := a
  obtain ⟨k,v⟩ := b
  constructor
  · intro same
    have uv : u=v := by
      funext q
      have h : emit (u q) (Sub (req q) g) = emit (v q) (Sub (req q) k) := same q
      cases hu : u q <;> cases hv : v q <;> simp [emit,hu,hv] at h <;> simp_all
    subst v
    have r : Rows (Active req u) g k := by
      rintro t ⟨q,hq,rfl⟩
      have h := same q
      simpa [obs,emit,hq] using h
    exact congrArg (fun z => (u,z)) (complete.mp r)
  · intro e
    change (u,Key (Active req u) g) = (v,Key (Active req v) k) at e
    have uv : u=v := congrArg Prod.fst e
    subst v
    have r : Rows (Active req u) g k := complete.mpr (congrArg Prod.snd e)
    intro q
    change emit (u q) (Sub (req q) g) = emit (u q) (Sub (req q) k)
    cases h : u q with
    | failed => rfl
    | ready => exact congrArg Answer.verdict (propext (r _ ⟨q,h,rfl⟩))

/-- The next status is external and common on each schedule.
    Legal rows may differ by schedule. -/
theorem extension (req : Q → Mask X) (legal : (Q → Status D) → Family X)
    (next : (Q → Status D) → Status D) (s : Mask X) :
    (∀ a b : State X Q D, legal a.2 a.1 → legal b.2 b.1 →
      Vepo.Agree (obs req) a b →
      emit (next a.2) (Sub s a.1) = emit (next b.2) (Sub s b.1)) ↔
    ∀ u, next u = .ready → Safe (legal u) (Active req u) s := by
  constructor
  · intro h u ready g k rg rk rows
    have e : key req (g,u) = key req (k,u) :=
      congrArg (fun z => (u,z)) (complete.mp rows)
    have := h (g,u) (k,u) rg rk ((tagged req _ _).mpr e)
    simpa [ready,emit] using this
  · rintro h ⟨g,u⟩ ⟨k,v⟩ rg rk same
    have e := (tagged req _ _).mp same
    have uv : u=v := congrArg Prod.fst e
    subst v
    change emit (next u) (Sub s g) = emit (next u) (Sub s k)
    cases ready : next u with
    | failed => rfl
    | ready =>
      have rows : Rows (Active req u) g k := complete.mpr (congrArg Prod.snd e)
      exact congrArg Answer.verdict (propext (h u ready g k rg rk rows))

#print axioms tagged
#print axioms extension
end Shared
