import GateSpines
namespace Envelope
namespace CoverDAG
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

open Rewire Rewire.Geometry
variable {on : Bool}

def source (w : Word) (a : Nat) := slot (cap w) a w.length

def Deletes (I : Nat → Prop) (E F : Graph) (x y : Nat) :=
  ¬I x ∧ ¬I y ∧ ¬F x y ∧ ∀ i j, E i j ↔ F i j ∨ (i=x ∧ j=y)

theorem removed (p : a∈w) :
    ¬graph w a false (source w a) (center w) := by
  intro t
  have l := (bound w a false).visible a p
  have s : center w<cap w := by unfold cap;omega
  unfold graph source at t
  generalize hx : slot (cap w) a w.length = x at t
  generalize hy : center w=y at t
  cases t with
  | @next i j u r =>
    have b := (slotLaw ((bound w a false).visible i u) (j+1)).2
    rw [← hy,Nat.div_eq_of_lt s] at b
    omega
  | @exit i j y r =>
    have e := congrArg (· % cap w) hx
    rw [(slotLaw l _).1,(slotLaw ((bound w a false).visible i r.1.1) _).1] at e
    exact r.2.elim (by simp) (fun z => z.elim (fun f => f e.symm) (fun f => f hy.symm))

theorem edge (p : a∈w) :
    Deletes (members w) (graph w a true) (graph w a false) (source w a) (center w) := by
  refine ⟨?_,fun u => Nat.lt_irrefl _ (middle u),removed p,?_⟩
  · intro u
    have l := (bound w a false).visible _ u
    have b := (slotLaw ((bound w a false).visible _ p) w.length).2
    unfold source at l
    rw [Nat.div_eq_of_lt l] at b
    have := List.length_pos_of_mem p
    omega
  intro i j
  constructor
  · intro e
    cases e with
    | next u b => exact .inl (.next u b)
    | @exit x d y r =>
      by_cases t : x=a ∧ j=center w
      · obtain ⟨rfl,rfl⟩ := t
        have f := ((centerRow p).mp r.1).2
        unfold base at f
        exact .inr ⟨by rw [source,show d=w.length by omega],rfl⟩
      exact .inl (.exit ⟨r.1,.inr (by omega)⟩)
  rintro (e|⟨rfl,rfl⟩)
  · cases e with
    | next u b => exact .next u b
    | exit r => exact .exit ⟨r.1,.inl rfl⟩
  exact .exit ⟨(centerRow p).mpr ⟨rfl,rfl⟩,.inl rfl⟩

#print axioms removed
#print axioms edge
end CoverDAG
end Envelope
