import LayerBound
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

def shifts (q : Nat) := (List.range (q-1)).map Nat.succ

theorem shiftLaw {i : Nat} : i∈shifts q ↔ 0<i ∧ i<q := by
  simp only [shifts,List.mem_map,List.mem_range]
  constructor
  · rintro ⟨k,h,rfl⟩;omega
  intro h
  exact ⟨i-1,by omega,by omega⟩

def atShift (ms : Word) (q i : Nat) (w : Word) :=
  relation ms q w (2*i) (2*q-2*i)

def ends (ms : Word) (q : Nat) (w : Word) :=
  relation ms q w 0 (2*q) ∧ relation ms q w (2*q) 0

theorem atShiftLaw (ms : Word) (q : Nat) : retain ms q =
    fun w => ends ms q w ∧ ∀ i∈shifts q, ¬atShift ms q i w := by
  funext w
  apply propext
  constructor
  · rintro ⟨l,r,y⟩
    refine ⟨⟨l,r⟩,?_⟩
    intro i m h
    have := shiftLaw.mp m
    exact y ⟨2*i,2*q-2*i,by omega,by omega,by omega,by omega,h⟩
  rintro ⟨⟨l,r⟩,y⟩
  refine ⟨l,r,?_⟩
  rintro ⟨i,j,m,h,e,z,t⟩
  apply y (i/2) (shiftLaw.mpr (by omega))
  rwa [atShift,show 2*(i/2)=i by omega,show 2*q-i=j by omega]

abbrev fullList (ms : Word) (q : Nat) := outputs ms (2*q) (2*q) (2*q)

noncomputable def V (ms : Word) (q : Nat) :=
  avoid (fullList ms q) (ends ms q) (atShift ms q) (shifts q)

theorem transfer (h : Guards ms q g) (a : 0<q) :
    0≤V ms q-signed ms (2*q-1) (2*q-1) (2*q) ∧
    V ms q-signed ms (2*q-1) (2*q-1) (2*q)≤
      (↑(2^(ms.count false)*((2*q+1)*2^(ms.length-q-g)) : Nat) : Int) := by
  have z := totalError h a
  rw [deviation,atShiftLaw] at z
  exact z

#print axioms transfer
end Layers
end EndTrim
