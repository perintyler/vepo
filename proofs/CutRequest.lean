import CutFlood
namespace CutModel
namespace Residue
open Flow

abbrev Request := Pin → Bool → Prop

def Must (R : Request) (p : Pin) (b : Bool) := p=.fixed b ∨ R p b
def FitsAll (R : Request) (x h : Bits) := ∀ p b, R p b → side x h p=b
def Feasible (g : Net) (R : Request) := ∃ x h, MinimumCut g x h ∧ FitsAll R x h
def Safe (es : Edges) (R : Request) :=
  ∀ p q, Must R p true → Must R q false → ¬Path es p q

def Upper (es : Edges) (S : RegionSet) : RegionSet :=
  fun q => ∃ p, S p ∧ Path es p q

theorem reached (s : Seen) (es : Edges) (q : Pin) :
    seen (flood s es) q ↔ Upper es (seen s) q := by
  obtain ⟨a,b,c⟩ := floodLaw s es
  constructor
  · apply c (Upper es (seen s)) _ _ q
    · rintro e m w ⟨p,u,v⟩
      exact ⟨p,u,.step m w v⟩
    exact fun i h => ⟨i,h,.refl⟩
  rintro ⟨p,u,v⟩
  exact follow b v (a p u)

variable {g : Net} {R : Request} {x h : Bits} {s : Seen}

theorem honor (a : FitsAll R x h) (p : Pin) (b : Bool) (t : Must R p b) :
    side x h p=b := by
  rcases t with rfl|u
  · rfl
  exact a p b u

theorem sound (a : Feasible g R) : Safe (remainder g) R := by
  obtain ⟨x,h,m,f⟩ := a
  intro p q u v r
  have z : side x h q=true := follow ((residual ..).mp m) r (honor f p true u)
  rw [honor f q false v] at z
  contradiction

def visible (s : Seen) : Bits := fun i => s (.var i)
def hidden (s : Seen) : Bits := fun i => s (.aux i)

theorem complete (a : Safe (remainder g) R)
    (t : ∀ i, seen s i ↔ Must R i true) :
    let z := flood s (remainder g)
    MinimumCut g (visible z) (hidden z) ∧ FitsAll R (visible z) (hidden z) := by
  let z := flood s (remainder g)
  have satisfy (p : Pin) (b : Bool) (u : Must R p b) : z p=b := by
    cases b with
    | true => exact (floodLaw ..).1 _ ((t _).mpr u)
    | false =>
      apply Bool.eq_false_iff.mpr
      intro w
      obtain ⟨i,m,v⟩ := (reached s (remainder g) p).mp w
      exact a i p ((t i).mp m) u v
  have eq (p : Pin) : side (visible z) (hidden z) p=z p := by
    cases p with
    | fixed b => exact (satisfy _ b (.inl rfl)).symm
    | _ => rfl
  constructor
  · rw [residual]
    have e : high (visible z) (hidden z)=seen z := by
      funext i
      rw [high,seen,eq]
    rw [e]
    exact (floodLaw ..).2.1
  exact fun p b u => (eq p).trans (satisfy _ _ (.inr u))

theorem criterion (g : Net) (R : Request) : Feasible g R ↔ Safe (remainder g) R := by
  classical
  refine ⟨sound,fun a => ?_⟩
  have t := complete (s:=fun i => decide (Must R i true)) a (by simp [seen])
  exact ⟨_,_,t⟩

#print axioms criterion
end Residue
end CutModel
