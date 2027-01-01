import CutCover
import CutTriangle
namespace CutModel

def instances (fs : List File) (D : SetList) :=
  (worlds D).map fun v => (v,prepare (restrict fs D v))

theorem ready (fs : List File) (D : SetList) :
    (∀ v∈worlds D, prepare (restrict fs D v) ≠ none) ↔ Balanced (delete (signs fs) D) := by
  simp only [ne_eq,reject,restrictLaw,pinLaw,Classical.not_not]
  obtain ⟨v,p,_⟩ := coversPins D (fun _ => false)
  exact ⟨fun h => h v p,fun h _ _ => h⟩

theorem batch {fs : List File} {D : SetList} (a : Balanced (delete (signs fs) D)) :
    (instances fs D).length = 2^D.length ∧
    (∀ c∈instances fs D, c.2≠none) ∧
    (∀ v s g, (v,some (s,g))∈instances fs D → ∀ x y,
      value g x y=price fs (force D v (flipBits s x))) ∧
    (∀ z, ∃ v s g, (v,some (s,g))∈instances fs D ∧
      force D v (flipBits s (flipBits s z))=z) := by
  have r := (ready fs D).mpr a
  refine ⟨by simp [instances,population],?_,?_,?_⟩
  · intro c t
    obtain ⟨v,m,rfl⟩ := List.mem_map.mp t
    exact r v m
  · intro v s g t x y
    obtain ⟨w,_,e⟩ := List.mem_map.mp t
    obtain ⟨rfl,h⟩ := Prod.mk.inj e
    rw [prepared h,restrictLaw]
    rfl
  intro z
  obtain ⟨v,m,b⟩ := coversPins D z
  cases e : prepare (restrict fs D v) with
  | none => exact False.elim (r v m e)
  | some c =>
    refine ⟨v,c.1,c.2,List.mem_map.mpr ⟨v,m,by simp [e]⟩,?_⟩
    rw [invert]
    funext i
    unfold force
    split
    · exact (b _ (by assumption)).symm
    rfl

#print axioms batch
end CutModel
