import EndRetain
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

variable {q g : Nat}

noncomputable def deviation (ms : Word) (q : Nat) :=
  hits (outputs ms (2*q) (2*q) (2*q)) (retain ms q) -
    signed ms (2*q-1) (2*q-1) (2*q)

theorem totalError (guard : Guards ms q g) (pos : 0<q) :
    0≤deviation ms q ∧
    deviation ms q≤(↑(2^(ms.count false)*((2*q+1)*2^(ms.length-q-g)) : Nat) : Int) := by
  have e : 2*q-1+1=2*q := by omega
  rw [deviation,bothEnds (by omega),e]
  have y := difference (outputs ms (2*q) (2*q) (2*q)) (cover ms q)
    (unique ..) (fun _ => sandwich (ms:=ms) e)
  exact ⟨y.1,Int.le_trans y.2 (Int.ofNat_le.mpr (coverLimit guard))⟩

#print axioms totalError
end EndTrim
