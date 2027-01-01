import LayerScalar
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

variable {W M B N m a b lo hi : Int}

variable {U V0 Y Z H J C : Int}

theorem sumDvd (f : I → Int) (a : ∀ i∈is, B ∣ f i) : B ∣ (is.map f).sum := by
  induction is with
  | nil => exact ⟨0,by simp⟩
  | cons i is ih =>
    rw [List.map_cons,List.sum_cons]
    exact Int.dvd_add (a i (by simp)) (ih (fun i h => a i (by simp [h])))

theorem altDvd (f : Nat → Int) (a : ∀ i, i≤n → B ∣ f i) : B ∣ alternating f n := by
  induction n with
  | zero => exact a _ (by omega)
  | succ n ih =>
    rw [alternating]
    exact Int.dvd_sub (a _ (by omega)) (ih (fun i h => a i (by omega)))

theorem lowDvd (a : ∀ k, k<n → ∀ js∈picks k is, B ∣ weight xs A F js) :
    B ∣ truncation xs A F is n-layer xs A F is n := by
  unfold truncation
  cases n with
  | zero => exact ⟨0,by simp [alternating]⟩
  | succ n =>
    have h : B ∣ alternating (layer xs A F is) n :=
      altDvd _ (fun k m => sumDvd _ (a k (by omega)))
    rw [alternating,show ∀ x y : Int, x-y-x= -y by intros;omega]
    exact Int.dvd_neg.mpr h

theorem sumLE (f : I → Int) (a : ∀ i∈is, f i≤B) : (is.map f).sum≤is.length*B := by
  induction is with
  | nil => simp
  | cons i is ih =>
    rw [List.map_cons,List.sum_cons,List.length_cons,Int.natCast_succ,Int.add_mul,Int.one_mul]
    have := ih (fun i h => a i (by simp [h]))
    have := a i (by simp)
    omega

#print axioms lowDvd
end Layers
end EndTrim
