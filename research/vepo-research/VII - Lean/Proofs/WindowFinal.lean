import WindowLocal
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

def exactLayers (ms : Word) (q K n : Nat) (A : Nat → Prop) :=
  ∀ j, j≤n+1 → ∀ xs∈picks j (shifts q), exactAt ms q K j A xs

theorem exactLayersLaw (a : 0<q) (c : Counts ms q K A) :
    exactLayers ms q K n A ↔ if n=0 then noSpan ms q else isolated ms q := by
  have e : exactLayers ms q K n A ↔ clean ms q n :=
    ⟨fun t j y xs h => (exactAtLaw a c h).mp (t j y xs h),
      fun t j y xs h => (exactAtLaw a c h).mpr (t j y xs h)⟩
  rw [e]
  split
  · subst n;exact cleanZero c
  exact cleanLaw a (by omega) c

theorem criterion (a : 0<q) (c : Counts ms q K A) :
    Model ms q K n (rate q A) ↔ room ms q n ∧
      (if n=0 then noSpan ms q else isolated ms q) := by
  have e (h : room ms q n) :
      Model ms q K n (rate q A) ↔ if n=0 then noSpan ms q else isolated ms q := by
    split
    · subst n
      exact bottomLaw a c h
    exact modelLaw a (by omega) c h
  exact ⟨fun t => ⟨needed a c t,(e (needed a c t)).mp t⟩,fun ⟨b,s⟩ => (e b).mpr s⟩

#print axioms exactLayersLaw
#print axioms criterion
end Window
end Layers
end EndTrim
