import BinaryOptimum
namespace Envelope
namespace Pool
open Copies Cells QueryDAG Transcript
variable {I : Nat → Prop} {E : Extension} {H G : Row}
variable {m a i j n x y : Nat} {w : Word}

def Preserves (I : Nat → Prop) (H G : Row) (p : Nat → Nat → Prop) :=
  ∀ w, Over I w → 2 ≤ w.length → ∀ j n, Best H w j n →
    ∃ i, Best G w i n ∧ p j i

theorem liftBest (s : Separate I H E) (l : 2 ≤ w.length)
    {p : Nat → Nat → Prop} (r : ∀ i, p i i)
    (h : Preserves I H G p) (b : Best (Path E H) w j n) :
    ∃ i, Sum (Path E G) w i n ∧ p j i := by
  by_cases f : E.fresh j
  · exact ⟨_,freshSum s f b.1,r _⟩
  obtain ⟨v,a,k,o,t,u,g,rfl⟩ := splitSum s f b.1
  have d : Best H v j k := by
    refine ⟨g,fun i y z => ?_⟩
    have := b.2 _ _ (u H i y z)
    unfold Before at *
    omega
  obtain ⟨i,e,q⟩ := h v o (by omega) _ _ d
  exact ⟨_,u G i k e.1,q⟩

theorem compare (s : Separate I H E) (l : 2 ≤ w.length)
    {p : Nat → Nat → Prop} (r : ∀ i, p i i)
    (h : Preserves I H G p) (b : Best (Path E H) w j n)
    (z : Best (Path E G) w x y) :
    y ≤ n ∧ (y=n → ∃ i, p j i ∧ x ≤ i) := by
  obtain ⟨i,k,f⟩ := liftBest s l r h b
  have := z.2 _ _ k
  unfold Before at *
  exact ⟨by omega,fun _ => ⟨_,f,by omega⟩⟩

theorem equalCost (s : Separate I H E) (t : Separate I G E) (l : 2 ≤ w.length)
    {p q : Nat → Nat → Prop} (r : ∀ i, p i i) (v : ∀ i, q i i)
    (h : Preserves I H G p) (g : Preserves I G H q)
    (b : Best (Path E H) w j n) :
    ∃ i, Best (Path E G) w i n := by
  obtain ⟨_,z,_⟩ := liftBest s l r h b
  obtain ⟨i,k,d⟩ := attain z
  have e := Nat.le_antisymm (compare s l r h b d).1 (compare t l v g d b).1
  exact ⟨i,e ▸ d⟩

def Loss (a i j : Nat) := i ≤ j ∧ (i≠a → j=i)

theorem liftLoss (s : Separate I H E) (t : Separate I G E) (l : 2 ≤ w.length)
    (h : Preserves I H G (Loss a)) (g : Preserves I G H (fun i j => j≤i))
    (b : Best (Path E H) w j n) :
    ∃ i, Best (Path E G) w i n ∧ Loss a j i := by
  have r : ∀ i, Loss a i i := fun _ => ⟨Nat.le_refl _,fun _ => rfl⟩
  obtain ⟨i,d⟩ := equalCost (q:=fun i j => j≤i) s t l r (fun i => Nat.le_refl i) h g b
  obtain ⟨_,⟨_,v⟩,f⟩ := (compare s l r h b d).2 rfl
  obtain ⟨_,y,z⟩ := (compare (p:=fun i j => j≤i) t l (fun i => Nat.le_refl i) g d b).2 rfl
  exact ⟨_,d,by omega,fun p => by have := v p;omega⟩

#print axioms equalCost
#print axioms liftLoss
end Pool
end Envelope
