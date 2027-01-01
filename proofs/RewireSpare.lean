import RewireCert
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Spares

def g0 : Arcs := [(0,1),(1,2),(2,3)]
def g1 : Arcs := [(0,1),(1,2),(2,3),(4,2)]
def g2 : Arcs := [(0,4),(1,2),(2,3),(4,2)]
def g3 : Arcs := [(0,4),(1,3),(2,3),(4,2)]
def g4 : Arcs := [(0,4),(1,3),(2,3),(4,1)]
def g5 : Arcs := [(0,4),(1,3),(2,1),(4,1)]
def g6 : Arcs := [(0,2),(1,3),(2,1),(4,1)]
def g7 : Arcs := [(0,2),(1,3),(2,1)]

theorem cert0 : Good g0 :=
  inspect (r:=[3,2,1,0,0]) (a:=1) (b:=2) (by decide)
theorem cert1 : Good g1 :=
  inspect (r:=[3,2,1,0,2]) (a:=1) (b:=2) (by decide)
theorem cert2 : Good g2 :=
  inspect (r:=[3,2,1,0,2]) (a:=4) (b:=2) (by decide)
theorem cert3 : Good g3 :=
  inspect (r:=[3,1,1,0,2]) (a:=4) (b:=2) (by decide)
theorem cert4 : Good g4 :=
  inspect (r:=[3,1,1,0,2]) (a:=4) (b:=1) (by decide)
theorem cert5 : Good g5 :=
  inspect (r:=[3,1,2,0,2]) (a:=4) (b:=1) (by decide)
theorem cert6 : Good g6 :=
  inspect (r:=[3,1,2,0,2]) (a:=2) (b:=1) (by decide)
theorem cert7 : Good g7 :=
  inspect (r:=[3,1,2,0,0]) (a:=2) (b:=1) (by decide)

theorem schedule : Steps vis 5 DAG (edge g0) (edge g7) 7 := by
  have s0 := move cert0 cert1 (x:=4) (by
    intro i p j
    simp [edge,g0,g1]
    grind)
  have s1 := move cert1 cert2 (x:=0) (by
    intro i p j
    simp [edge,g1,g2]
    grind)
  have s2 := move cert2 cert3 (x:=1) (by
    intro i p j
    simp [edge,g2,g3]
    grind)
  have s3 := move cert3 cert4 (x:=4) (by
    intro i p j
    simp [edge,g3,g4]
    grind)
  have s4 := move cert4 cert5 (x:=2) (by
    intro i p j
    simp [edge,g4,g5]
    grind)
  have s5 := move cert5 cert6 (x:=0) (by
    intro i p j
    simp [edge,g5,g6]
    grind)
  have s6 := move cert6 cert7 (x:=4) (by
    intro i p j
    simp [edge,g6,g7]
    grind)
  exact .join s0 (.join s1 (.join s2 (.join s3 (.join s4 (.join s5 s6)))))

theorem impossible : ¬Track vis 4 (fun _ => True) (edge g0) (edge g7) := by
  intro h
  have m := active cert0.near (I:=vis) (.inl rfl) (.inr rfl)
  have r : Near (edge g7) 1 3 1 := by
    refine ⟨.step (by simp [edge,g7]) (.self _),?_⟩
    intro k q
    cases q
    omega
  have s := (frozenColumn h m).mpr r
  have z := s.1
  cases z with
  | step e p =>
    cases p
    simp [edge,g0] at e

theorem sharp :
    Marks vis (edge g0)=Marks vis (edge g7) ∧
    Substitutable vis (row vis (edge g0)) (row vis (edge g7)) ∧
    ¬Track vis 4 (fun _ => True) (edge g0) (edge g7) ∧
    Steps vis 5 DAG (edge g0) (edge g7) 7 := by
  have eq := sameMarks (forget (uncount schedule))
  exact ⟨eq,observer cert0.box cert7.box eq,impossible,schedule⟩

#print axioms sharp
end Spares
end Rewire
end Envelope
