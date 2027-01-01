import LayerExplicit
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

variable {W M B N m a b lo hi : Int}

variable {U V0 Y Z H J C : Int}

variable {D K P h j e : Nat} {edges : List I → Nat}

variable {t L : Nat}

theorem explicitBudget (m : n+4≤t) (h : L≤4*t^3) (p : 0<L)
    (a : markers ms=holes t) (b : Guards ms (distance t L) (spacing t)) :
    Budget ms (distance t L) (spacing t) (copies t) n := by
  have w : spacing t≤width ms (distance t L) := by
    obtain ⟨ys,e⟩ := b.initial
    unfold width
    rw [e,List.length_append,List.length_replicate]
    omega
  refine ⟨?_,b,?_,explicitBits m h,?_⟩
  · rw [distance,Nat.mul_succ];omega
  · rw [a];exact explicitSpace m w
  rw [a];exact explicitPhase m h

def solve (ms : Word) (t L n N : Nat) : Int :=
  recoverOne ms (distance t L) (copies t) n N

def single (ms : Word) (t L : Nat) := Tags.instanceWord ms (2*distance t L)

theorem direct {edges : List Nat → Nat}
    (m : n+4≤t) (h : L≤4*t^3) (p : 0<L)
    (a : markers ms=holes t) (b : Guards ms (distance t L) (spacing t))
    (model : Model ms (distance t L) (copies t) n edges) :
    solve ms t L n (texts (single ms t L) (2*distance t L)).length=
      answer (shifts (distance t L)) edges n :=
  oneAnswer (explicitBudget m h p a b) model

#print axioms direct
end Layers
end EndTrim
