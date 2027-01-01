import RewireSerialize
import EditPlan
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Planner
open Duel.Data
variable {ids : Word} {f g : Nat → Word} {T U : Winners.Table}

def arcs (f : Nat → Word) : Graph := fun i j => j∈f i

def walk (f : Nat → Word) (j : Nat) : Nat → Nat → Bool
  | 0, i => decide (i=j)
  | d+1, i => (f i).any (walk f j d)

theorem walkLaw : walk f j d i=true ↔ Route (arcs f) i j d := by
  induction d generalizing i with
  | zero =>
    simp only [walk,decide_eq_true_eq]
    constructor
    · rintro rfl;exact .self _
    intro p;cases p;rfl
  | succ d ih =>
    simp only [walk,List.any_eq_true,ih]
    constructor
    · rintro ⟨k,m,p⟩
      exact .step m p
    intro p
    cases p with
    | step e s => exact ⟨_,e,s⟩

def table (B : Nat) (f : Nat → Word) : Winners.Table := fun i j =>
  (List.range B).find? (fun n => walk f j n i)

theorem found (h : Box I (arcs f) B) (a : i<B) (t : Near (arcs f) i j d) :
    table B f i j=some d := by
  have k := short h a t
  obtain ⟨u,e⟩ := Nat.exists_eq_add_of_le (show d+1≤B from k)
  apply List.find?_eq_some_iff_append.mpr
  refine ⟨walkLaw.mpr t.1,List.range d,(List.range u).map (fun x => d+1+x),?_,?_⟩
  · rw [e,List.range_add,List.range_succ,List.append_assoc]
    rfl
  intro n m
  have s := List.mem_range.mp m
  simp only [Bool.not_eq_true']
  apply Bool.eq_false_iff.mpr
  exact fun z => Nat.not_le_of_lt s (t.2 _ (walkLaw.mp z))

theorem tableLaw (h : Box I (arcs f) B) (a : i<B) :
    table B f i j=some d ↔ Near (arcs f) i j d := by
  refine ⟨fun p => ?_,found h a⟩
  obtain ⟨k,v⟩ := nearest (walkLaw.mp (List.find?_some (p:=fun n => walk f j n i) p))
  exact (Option.some.inj ((found h a v).symm.trans p)) ▸ v

#print axioms tableLaw
end Planner
end Rewire
end Envelope
