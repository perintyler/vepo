import WindowBottom
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

def inside (ms : Word) (q : Nat) :=
  ∀ j, ms[j]?=some false → q≤j ∧ j<width ms q

def link (ms : Word) (d i : Nat) := ms[i]?=some false ∧ ms[i+d]?=some false

noncomputable def correlation (ms : Word) (d : Nat) :=
  hits (List.range ms.length) (link ms d)

theorem translate (b : inside ms q) (u : i<j) (v : j≤q) :
    hits (cells ms q) (fun x => marked ms i x ∧ marked ms j x)=correlation ms (j-i) := by
  have t := (subCount (A:=link ms (j-i)) (sample (ms:=ms) (show i≤q by omega))
    List.nodup_range).mpr (fun l _ y => inSegment.mpr (by have := b l y.1;omega))
  rw [segment,mapHits] at t
  rw [correlation,← t]
  simp only [link,marked,Nat.add_assoc,Nat.add_sub_of_le (Nat.le_of_lt u)]

theorem localLaw :
    Counts ms q K A ↔ inside ms q ∧
      ∀ d, 0<d → d≤q → correlation ms d=amountAt A K d := by
  constructor
  · intro c
    have t := centered.mp c.one
    refine ⟨t,?_⟩
    intro d u v
    have e := c.two 0 d u v
    rwa [translate t u v,Nat.sub_zero] at e
  rintro ⟨t,b⟩
  refine ⟨centered.mpr t,?_⟩
  intro i j u v
  rw [translate t u v]
  exact b _ (by omega) (by omega)

#print axioms localLaw
end Window
end Layers
end EndTrim
