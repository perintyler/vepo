import EndFirst
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

variable {q g : Nat}

structure Guards (ms : List Bool) (q g : Nat) : Prop where
  initial : ∃ ys, ms=List.replicate (q+g) true++ys
  afterMarker : ∀ xs ys, ms=xs++false::ys →
    q≤xs.length ∧ xs.length+g+q≤ms.length ∧ ∃ zs, ys=List.replicate g true++zs

def place (q i j : Nat) (w : Word) := pad (4*q-i) ++ w ++ pad (4*q-j)

theorem phaseLoss (p : Pattern ms 0 u) (z : Pattern ms 0 v)
    (a : Pattern ms d w) (guard : Guards ms q g) (b : i+d≤2*q)
    (bad : i%2=1 ∨ 0<d) :
    (meet (overlap q u v) (place q i j w)).count true + g ≤ ms.length-q := by
  unfold place
  by_cases t : i%2=1
  · obtain ⟨ys,e⟩ := guard.initial
    have s : q+g≤ms.length := by simp [e]
    rw [e] at a
    obtain ⟨r,rfl,_⟩ := runBits a
    rw [← List.append_assoc,List.append_assoc (pad _ ++ _)]
    have y : (pad (4*q-i)).length=4*q-i := by simp [pad]
    exact loss (h:=0) p z (by omega) (by omega) (by omega) (by omega)
  obtain ⟨xs,ys,l,r,e,rfl,m,y⟩ := first a (bad.resolve_left t)
  obtain ⟨x,s,zs,rfl⟩ := guard.afterMarker xs ys e
  obtain ⟨r',rfl,_⟩ := runBits y
  have f : l.length+0=2*xs.length := maskLength m
  let left := pad (4*q-i) ++ l ++ [false]
  have len : left.length=4*q-i+l.length+1 := by simp [left,pad,Nat.add_assoc]
  rw [show pad (4*q-i) ++ (l++false::(strip g ++ r')) ++ pad (4*q-j)=
    left ++ strip g ++ (r'++pad (4*q-j)) by simp [left]]
  exact loss (h:=xs.length-i/2) p z (by omega) (by omega) (by omega) (by omega)

#print axioms phaseLoss
end EndTrim
