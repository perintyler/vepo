import ScheduleLaw
import Controls
namespace Shared
namespace Replay
open Schedule Profiles.Linear

abbrev State := Bool × Bool
abbrev Query := Bool × Bool

def bitJoin (base left right : Bool) := if left=base then right else left
def run (h j : Bool) := if j then bitJoin (!h) true false else true

def render (u v : Bool) : List Bool := List.replicate u.toNat false ++ List.replicate v.toNat false
def ok (x : State) (q : Query) := run x.1 q.1 && decide (render x.2 q.2≠[false,false])

theorem ancestor (h j : Bool) : run h j=Vepo.answer h j := by
  cases h <;> cases j <;> decide

theorem product (x : State) (q : Query) : ok x q=Controls.verdict x.1 x.2 q.1 q.2 := by
  obtain ⟨h,u⟩ := x
  obtain ⟨j,v⟩ := q
  cases h <;> cases j <;> cases u <;> cases v <;> decide

theorem independent (x y : State) : (∀ q, ok x q=ok y q) ↔ x=y := by
  constructor
  · intro e
    have a := e (true,false)
    have b := e (false,true)
    simp only [product,Controls.verdict,Vepo.answer,Bool.not_true,Bool.not_false,
      Bool.and_false,Bool.or_false,Bool.and_true,Bool.or_true,Bool.true_and] at a b
    exact Prod.ext a (by grind)
  rintro rfl _
  rfl

theorem coupled (x y : State) : (∀ b, ok x (b,b)=ok y (b,b)) ↔
    (x.1 && !x.2)=(y.1 && !y.2) := by
  simp only [product]
  exact Controls.diagonal _ _ _ _

def acquire (enabled value : Bool) := if enabled then some value else none

theorem duplicate (a b v : Bool) :
    (acquire a v,acquire b v)=(acquire a v,acquire a v) ↔ a=b := by
  cases a <;> cases b <;> cases v <;> decide

#print axioms coupled
#print axioms independent
#print axioms duplicate
end Replay
end Shared
