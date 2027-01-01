import LayerShift
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

variable {W M B N m a b lo hi : Int}

def rounded (W B N : Int) := (N+B)/W

def read (W M B N : Int) := rounded W B N % M

theorem windowLaw (h : 0<W) (c e : Int) :
    rounded W B (c*W+e)=c ↔ 0≤e+B ∧ e+B<W := by
  rw [rounded,Int.ediv_eq_iff_of_pos h]
  omega

theorem exactBias (h : 0<W) (t : lo≤hi) :
    (∀ c e, lo≤e → e≤hi → rounded W B (c*W+e)=c) ↔ 0≤lo+B ∧ hi+B<W := by
  constructor
  · intro p
    exact ⟨((windowLaw h _ _).mp (p 0 lo (Int.le_refl _) t)).1,
      ((windowLaw h _ _).mp (p 0 hi t (Int.le_refl _))).2⟩
  intro y c e u v
  rw [windowLaw h]
  omega

theorem readLaw (h : 0<W) (t : hi-lo<W) (u : 0≤m) (v : m<M) (c e : Int)
    (x : lo≤e) (y : e≤hi) : read W M (-lo) ((m+c*M)*W+e)=m := by
  rw [read,(windowLaw h _ _).mpr (by omega),Int.add_mul_emod_self_right,
    Int.emod_eq_of_lt u v]

def Robust (W M lo hi : Int) (f : Int → Int) :=
  ∀ m c e, 0≤m → m<M → lo≤e → e≤hi → f ((m+c*M)*W+e)=m

theorem robustLaw (h : 0<W) (l : 2≤M) :
    (∃ f, Robust W M lo hi f) ↔ hi-lo<W := by
  constructor
  · rintro ⟨f,z⟩
    apply Classical.byContradiction
    intro e
    have x := z 0 0 (lo+W) (by omega) (by omega) (by omega) (by omega)
    have y := z 1 0 lo (by omega) (by omega) (by omega) (by omega)
    simp [Int.add_comm W lo] at x y
    omega
  exact fun z => ⟨read W M (-lo),fun _ c e u v => readLaw h z u v c e⟩

theorem tie : rounded 8 4 (-4)=0 ∧ rounded 8 4 4=1 ∧ read 8 5 4 (5*8)=0 := by decide

#print axioms robustLaw
end Layers
end EndTrim
