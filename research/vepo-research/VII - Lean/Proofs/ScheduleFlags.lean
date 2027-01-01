import ScheduleProduct
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

abbrev Group (X S : Type) := (S → Bool) × List (X → Bool)

def bit (b : Bool) : Rat := if b then 1 else 0
def test (t : X → Bool) : Feature X := fun x => bit (t x)

def answer (a : S → Bool) (t : X → Bool) (z : X × S) : Option Bool :=
  if a z.2 then some (t z.1) else none

def flag (a : S → Bool) (t : X → Bool) (o : Option Bool) : Feature (X × S) :=
  fun z => if answer a t z=o then 1 else 0

def outputs (g : Group X S) := g.2.flatMap fun t =>
  [flag g.1 t none,flag g.1 t (some false),flag g.1 t (some true)]

def localCols (g : Group X S) : List (Feature X) := ones X::g.2.map test
def liftGroup (g : Group X S) : Block X S := (test g.1,localCols g)

variable {a : S → Bool} {t : X → Bool} {u : Group X S} {ws : List (Feature (X × S))}

theorem yes : flag a t (some true)=tensor (test a) (test t) := by
  funext x
  cases e : a x.2 <;> cases h : t x.1 <;>
    simp [flag,answer,tensor,test,bit,e,h]

theorem available : tensor (test a) (ones X)=
    (fun x => flag a t (some false) x+flag a t (some true) x) := by
  funext x
  cases e : a x.2 <;> cases h : t x.1 <;>
    simp [flag,answer,tensor,test,ones,bit,e,h,Rat.mul_one,Rat.zero_add,Rat.add_zero]

theorem sumOne : ones (X × S)=(fun x => flag a t none x+tensor (test a) (ones X) x) := by
  funext x
  cases e : a x.2 <;> simp [flag,answer,tensor,test,ones,bit,e,Rat.mul_one,Rat.zero_add,Rat.add_zero]

theorem inverseFlags (m : t∈u.2) (h : covers ws (outputs u)) :
    Span ws (ones (X × S)) ∧ Span ws (tensor (test u.1) (ones X)) ∧
    Span ws (tensor (test u.1) (test t)) := by
  have l : Span ws (flag u.1 t (some false)) :=
    h _ (List.mem_flatMap.mpr ⟨_,m,by simp⟩)
  have r : Span ws (flag u.1 t (some true)) :=
    h _ (List.mem_flatMap.mpr ⟨_,m,by simp⟩)
  have v : Span ws (tensor (test u.1) (ones X)) := by
    rw [available (t:=t)];exact .add l r
  refine ⟨?_,v,yes ▸ r⟩
  rw [sumOne (a:=u.1) (t:=t)]
  exact .add (h _ (List.mem_flatMap.mpr ⟨_,m,by simp⟩)) v

#print axioms inverseFlags
end Schedule
end Shared
