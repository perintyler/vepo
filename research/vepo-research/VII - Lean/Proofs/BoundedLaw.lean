import BoundedHistory
namespace Envelope
namespace Length
open Copies
variable {I : Nat → Prop} {H G : Row} {E : Extension} {B d k m i j n : Nat} {w : Word}

theorem reverse (s : SameTo I H G m) : SameTo I G H m := by
  intro E l g h v o t
  obtain ⟨a,b,c⟩ := s E l h g v o t
  exact ⟨a.symm,fun _ => (b _).symm,fun _ => (c _).symm⟩

theorem thresholdTo (h : Bound I H B) (g : Bound I G B) (s : SameTo I H G m)
    (a : I i) (o : Over I w) (l : w ≠ []) (t : (i::w).length ≤ m) (b : j<B) :
    (∃ u, Best H (i::w) j u ∧ u ≤ k) ↔ (∃ u, Best G (i::w) j u ∧ u ≤ k) := by
  rw [← threshold h a o l b,← threshold g a o l b]
  have len : (test B k w).length ≤ m := by simpa [test] using t
  apply (s _ (lawful h a) (apart h) (apart g) _ _ len).2.1
  intro z y
  right
  simp only [test,List.mem_cons,List.mem_map] at y
  rcases y with rfl|⟨x,v,rfl⟩
  · exact .inl (by omega)
  exact .inr ⟨x,o _ v,rfl⟩

theorem recoverTo (h : Bound I H B) (g : Bound I G B) (s : SameTo I H G m)
    (o : Over I w) (l : 2 ≤ w.length) (t : w.length ≤ m)
    (p : Best H w j n) : Best G w j n := by
  cases w with
  | nil => simp at l
  | cons x w =>
    have ix := o x (by simp)
    have r : Over I w := fun _ z => o _ (List.mem_cons_of_mem _ z)
    have ne : w ≠ [] := by intro e;subst w;simp at l
    obtain ⟨_,q⟩ := common p.1 x (by simp)
    have lt := (h.row _ _ _ q).2
    have eq := fun k => thresholdTo (k:=k) h g s ix r ne t lt
    obtain ⟨u,b,a⟩ := (eq n).mp ⟨n,p,Nat.le_refl _⟩
    obtain ⟨v,f,z⟩ := (eq u).mpr ⟨u,b,Nat.le_refl _⟩
    have := (unique p f).2
    exact (show u=n by omega) ▸ b

theorem boundedLaw (h : Bound I H B) (g : Bound I G B) (l : 2 ≤ m) :
    SameTo I H G m ↔ Leaves.ReachEq I H G ∧ ExactTo I H G m := by
  refine ⟨fun s => ⟨?_,?_⟩,fun z => sufficesTo z.1 z.2⟩
  · intro x y ix iy
    apply Classical.byContradiction
    intro no
    obtain ⟨f,a,b,_,o,e⟩ := Duel.exposeReach h g ix iy no
    exact e (s _ f a b _ o l).1
  intro v o d t j n
  exact ⟨recoverTo h g s o d t,recoverTo g h (reverse s) o d t⟩

#print axioms boundedLaw
end Length
end Envelope
