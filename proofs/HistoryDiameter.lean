import CountDeterminant
import KernelSharp
namespace Envelope
namespace Diameter
open Exterior.Packing Winners Duel Length Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {ids ls rs w : Word} {B i k : Nat}

theorem compress (h : Valid H I T) (l : Listed I H ids ls)
    (p : Brief.Prices T ids k) (a : 2≤k) (t : Residual.Live H I [] i) :
    ∃ v : Word, Over I v ∧ v.length ≤ Exterior.Packing.cap ids.length k ∧ Picks H v i := by
  obtain ⟨w,e⟩ := existsWord h l (u:=[]) (by simp [Over]) t
  obtain ⟨ys,y,_⟩ := Option.map_eq_some_iff.mp e
  obtain ⟨zs,f,r,b⟩ := formula (Counts.found y).1 (Brief.problemSize p a) (by omega)
  obtain ⟨o,v⟩ := selected h l (sub (xs:=choices T ids i) (ys:=zs))
  refine ⟨_,o,?_,((problemLaw h o v (l.covers _ o)).mp f).2⟩
  rw [Brief.count r]
  exact Nat.le_trans b (mono (List.length_filter_le ..) (by omega))

theorem exclude (h : Valid H I T) (g : Valid G I U) (l : Listed I H ids ls)
    (r : Listed I G ids rs) (p : Brief.Prices T ids k) (q : Brief.Prices U ids k)
    (a : 2≤k) (t : ExactTo I H G (Exterior.Packing.cap ids.length k)) : NoWin I H G := by
  intro j w
  obtain ⟨v,o,b,len,n,y⟩ := compress (usable h g) (paired l r) (Brief.mixed p q) a w
  obtain ⟨f,z⟩ := strict.mp y
  exact z _ _ ((t v o len b j n).mp f).1 (.inr ⟨rfl,Nat.le_refl _⟩)

theorem pure (h : Valid H I T) (g : Valid G I U) (l : Listed I H ids ls)
    (r : Listed I G ids rs) (p : Brief.Prices T ids k) (q : Brief.Prices U ids k)
    (a : 2≤k) :
    Pure I H G ↔ ExactTo I H G (Exterior.Packing.cap ids.length k) := by
  refine ⟨fun f _ o l _ => f _ o l,fun t => ?_⟩
  exact pureLaw.mpr ⟨exclude h g l r p q a t,
    exclude g h r l q p a (fun _ o m s j n => (t _ o m s j n).symm)⟩

def Limited (I : Nat → Prop) (H : Row) (k : Nat) :=
  ∀ x, I x → ∀ j, Reach H x j → dist H x j ≤ k

theorem present (m : ∀ x, x ∈ ids ↔ I x) (b : Bound I H B) (l : Limited I H k) :
    ∃ T, Valid H I T ∧ Listed I H ids (List.range B) ∧ Brief.Prices T ids k := by
  classical
  let T : Table := fun x j => if Reach H x j then some (dist H x j) else none
  refine ⟨T,⟨?_,?_⟩,⟨m,?_⟩,?_⟩
  · intro x _ i
    simp [T]
  · intro x _ i f
    simp [T,f]
  · intro v _ a j p
    obtain ⟨x,e⟩ := List.exists_mem_of_ne_nil v (by intro z;subst v;simp at a)
    obtain ⟨n,y⟩ := p x e
    exact List.mem_range.mpr (b.row _ _ _ y).2
  intro x e j
  by_cases f : Reach H x j
  · simpa [T,f] using l x ((m x).mp e) j f
  simp [T,f]

def cutoff (d k : Nat) := max 2 (Exterior.Packing.cap d k)

theorem history (m : ∀ x, x ∈ ids ↔ I x) (b : Bound I H B) (g : Bound I G B)
    (p : Limited I H k) (q : Limited I G k) (a : 2≤k) :
    Substitutable I H G ↔ SameTo I H G (cutoff ids.length k) := by
  refine ⟨fun t E z u v w o _ => t E z u v w o,fun t => ?_⟩
  obtain ⟨r,f⟩ := (boundedLaw b g (Nat.le_max_left ..)).mp t
  obtain ⟨_,h₁,l₁,p₁⟩ := present m b p
  obtain ⟨_,h₂,l₂,p₂⟩ := present m g q
  exact (Duel.history b g).mpr ⟨r,(pure h₁ h₂ l₁ l₂ p₁ p₂ a).mpr
    (fun _ o l e => f _ o l (Nat.le_trans e (Nat.le_max_right ..)))⟩

#print axioms pure
#print axioms history
end Diameter
end Envelope
