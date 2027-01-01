import AttachScale
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

namespace Fork
def V (x : Nat) := x<2
def short : Row := fun x c n => V x ∧ ((x=c ∧ n=0) ∨ (c=2 ∧ n=1))

theorem hb : Bound V short 3 := by
  constructor <;> simp only [short,V] <;> intros <;> omega

theorem gb : Bound V (twice short) 3 := by
  refine ⟨hb.visible,?_⟩
  rintro x c n ⟨_,t,_⟩
  exact hb.row _ _ _ t

theorem hu : UnitRows V short :=
  ⟨fun _ i => ⟨i,Or.inl ⟨rfl,rfl⟩⟩,by simp [short]⟩

theorem gu : UnitRows V (twice short) := by
  refine ⟨fun x i => ⟨0,hu.refl x i,rfl⟩,?_⟩
  rintro x d ⟨k,t,e⟩
  exact hu.zero x d (by rwa [show 0=k by omega])

theorem gap : ¬ Pure V short (twice short) := by
  have h : Best short [0,1] 2 2 := by
    refine ⟨⟨1,1,by simp [short,V],⟨1,0,by simp [short,V],rfl,rfl⟩,rfl⟩,?_⟩
    rintro d m ⟨_,_,⟨_,t⟩,⟨_,_,⟨_,u⟩,e,rfl⟩,rfl⟩
    simp only [Sum] at e
    unfold Before;omega
  intro p
  obtain ⟨k,r,b⟩ := scaleBest.mp ((p _ (by simp [Over,V]) (by decide) _ _).mp h)
  have := (unique h r).2
  omega

theorem sharp {R : FilterWord} (u : Keeps R) :
    TestsOn R (fun q : Ask V 3 => Narrow q.extension 1) short (twice short) ∧
    ¬ (∀ q : Ask V 3, answer R short q ↔ answer R (twice short) q) := by
  refine ⟨fun q k => ?_,fun p => gap ((law hb gb u).mp p)⟩
  rw [inspect hb u,inspect gb u]
  exact blind (sep hb q.good.late) (sep gb q.good.late) k

#print axioms sharp
end Fork
end Attached
end Envelope
