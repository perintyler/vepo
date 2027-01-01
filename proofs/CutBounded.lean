import CutUnion
namespace CutModel
namespace Residue

variable {f : Energy} {D : SetList} {v x : Bits}

def part (f : Energy) (D : SetList) (v : Bits) : Family :=
  fun x => Best f x ∧ Pinned D v x

theorem fixed (p : Pinned D v x) : force D v x=x := by
  funext i
  unfold force
  split
  · exact (p i (by assumption)).symm
  rfl

theorem down (a : part f D v x) : Best (CutModel.residual f D v) x := by
  intro y
  rw [CutModel.residual,fixed a.2]
  exact a.1 _

theorem up {y : Bits} (a : part f D v y) (p : Best (CutModel.residual f D v) x) :
    part f D v (force D v x) := by
  have u := p y
  simp only [CutModel.residual,fixed a.2] at u
  exact ⟨fun z => Int.le_trans u (a.1 z),fun i m => by simp [force,m]⟩

theorem partWidth (s : Switchable (CutModel.residual f D v)) : Width (part f D v) 2 := by
  by_cases a : ∃ x, part f D v x
  · obtain ⟨y,t⟩ := a
    apply widthTwo
    intro A h
    let B : Test := fun i b => A i b ∧ i∉D
    have u : Compatible (Best (CutModel.residual f D v)) B := by
      intro i b j c p q
      obtain ⟨x,m,g,k⟩ := h i b j c p.1 q.1
      exact ⟨x,down m,g,k⟩
    obtain ⟨x,r,g⟩ := (localBest s B).mpr u
    refine ⟨_,up t r,?_⟩
    intro i b w
    unfold force
    split
    · rename_i d
      obtain ⟨z,m,c,_⟩ := h i b i b w w
      exact (m.2 i d).symm.trans c
    exact g i b ⟨w,by assumption⟩
  exact fun _ _ => ⟨[],by decide,by simp [Sub,gave],fun ⟨x,p,_⟩ => a ⟨x,p⟩⟩

theorem decompose (f : Energy) (D : SetList) : Best f=Union (part f D) (worlds D) := by
  funext x
  apply propext
  obtain ⟨v,m,p⟩ := coversPins D x
  exact ⟨fun a => ⟨v,m,a,p⟩,fun ⟨_,_,a,_⟩ => a⟩

theorem bound {fs : List File} (a : Balanced (delete (signs fs) D)) :
    Width (Best (price fs)) (2^(D.length+1)) := by
  rw [decompose _ D,Nat.pow_succ,Nat.mul_comm,← population]
  exact unionWidth _ _ (fun v => partWidth ((pinLaw _ _ v).mpr a))

#print axioms bound
end Residue
end CutModel
