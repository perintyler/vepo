import LayerPicks
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

def sign : Nat → Int → Int
  | 0,x => x
  | n+1,x => -sign n x

theorem signCases (n : Nat) : sign n=id ∨ sign n=Int.neg := by
  induction n with
  | zero => exact Or.inl rfl
  | succ n ih =>
    rcases ih with h|h
    · right;funext x;rw [sign,h];rfl
    · left;funext x;rw [sign,h];exact Int.neg_neg x

theorem signSub (x y : Int) : sign n (x-y)=sign n x-sign n y := by
  rcases signCases n with h|h <;> rw [h]
  · rfl
  change -(x-y) = -x - -y
  omega

def alternating (f : Nat → Int) : Nat → Int
  | 0 => f 0
  | n+1 => f (n+1)-alternating f n

noncomputable def truncation (xs : List X) (A : X → Prop) (F : I → X → Prop)
    (is : List I) (n : Nat) := alternating (layer xs A F is) n

theorem dropIndex :
    avoid xs A F (i::is)=avoid xs A F is-avoid xs (fun x => A x ∧ F i x) F is := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    unfold avoid at *
    rw [step,step x xs (fun y => A y ∧ ∀ j∈is, ¬F j y),step x xs (fun y => (A y ∧ F i y) ∧ ∀ j∈is, ¬F j y)]
    rw [ih]
    simp only [List.forall_mem_cons]
    grind

theorem addIndex :
    truncation xs A F (i::is) (n+1)=
      truncation xs A F is (n+1)+truncation xs (fun x => A x ∧ F i x) F is n := by
  unfold truncation
  induction n with
  | zero => simp only [alternating,push,zeroLayer];omega
  | succ n ih =>
    rw [alternating,push,ih]
    simp only [alternating]
    omega

#print axioms addIndex
end Layers
end EndTrim
