import FixedShortest
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

def prior (ids : Word) (B : Nat) (T : Winners.Table) (p : Nat → Bool) (i j : Nat) :=
  match T i j with
  | some (d+1) => (List.range B).any fun x => p x && decide (T i x=some d) && can ids B T x j
  | _ => true

theorem priorLaw {p : Nat → Bool} : prior ids B T p i j=true ↔
    ∀ d, T i j=some (d+1) → ∃ x, p x=true ∧ T i x=some d ∧ Allowed ids B T x j := by
  unfold prior
  cases e : T i j with
  | none => simp
  | some d =>
    cases d with
    | zero => simp
    | succ d =>
      simp only [List.any_eq_true,List.mem_range,Bool.and_eq_true,decide_eq_true_eq,canLaw]
      simp [Allowed];grind

def ready (ids : Word) (B : Nat) (T : Winners.Table) : Nat → Nat → Bool
  | 0,_ => false
  | n+1,j => decide (j<B) && ids.all fun i => prior ids B T (ready ids B T n) i j

theorem readyLaw : ready ids B T (n+1) j=true ↔ j<B ∧
    ∀ i∈ids, ∀ d, T i j=some (d+1) →
      ∃ x, ready ids B T n x=true ∧ T i x=some d ∧ Allowed ids B T x j := by
  simp only [ready,Bool.and_eq_true,decide_eq_true_eq,List.all_eq_true,priorLaw]

theorem later (s : ready ids B T a x=true) (l : a≤b) : ready ids B T b x=true := by
  induction a generalizing x b with
  | zero => simp [ready] at s
  | succ a ih =>
    cases b with
    | zero => omega
    | succ b =>
      obtain ⟨p,q⟩ := readyLaw.mp s
      refine readyLaw.mpr ⟨p,?_⟩
      intro i m d t
      obtain ⟨z,r,v,u⟩ := q _ m d t
      exact ⟨z,ih r (by omega),v,u⟩

theorem enabled (h : Real ids B T E) (g : DAG E) (a : j<B)
    (v : height B E j≤n) : ready ids B T n j=true := by
  classical
  induction n generalizing j with
  | zero =>
    have m : j∈(List.range B).filter (fun i => decide (Reaches E i j)) :=
      List.mem_filter.mpr ⟨List.mem_range.mpr a,decide_eq_true ⟨_,.self _⟩⟩
    have z := List.length_pos_of_mem m
    unfold height at v
    omega
  | succ n ih =>
    refine readyLaw.mpr ⟨a,?_⟩
    intro i m d t
    obtain ⟨x,p,q⟩ := (necessaryRule h).tight _ m _ a _ t
    have := earlier h.1 g q
    exact ⟨x,ih (h.1.2 x j q).1 (by omega),p,(necessaryRule h).legal _ _ q⟩

#print axioms enabled
end Fixed
end Geometry
end Rewire
end Envelope
