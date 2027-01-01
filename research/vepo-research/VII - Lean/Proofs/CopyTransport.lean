import CopyAssemble
namespace CutModel
namespace Allocation
open Copies
variable {es : List Lot} {s t : Volume}

theorem backward (h : ∀ e∈es, good e) (w : room es s t) (p : route es s t) :
    ∃ v, plan es v ∧ between es s t v := by
  induction es generalizing s t with
  | nil => exact ⟨fun _ => 0,fun _ => rfl,by intro i;simpa [aggregate] using p i⟩
  | cons e es ih =>
    obtain ⟨a,b,i,j,k,l,m⟩ := p
    have c := h e (by simp)
    obtain ⟨v,q,d⟩ := ih (fun _ g => h _ (by simp [g])) (remaining e c w a b i j k l) m
    exact assemble e c w a b i j k l d q

def left (es : List Lot) (v : Volume) : Volume := fun i => v i-aggregate low es i
def right (es : List Lot) (v : Volume) : Volume := fun i => aggregate high es i-v i

theorem transport (h : ∀ e∈es, good e) (v : Volume) :
    plan es v ↔ route es (left es v) (right es v) := by
  refine ⟨fun p => forward p h (fun _ => ⟨Int.le_refl _,Int.le_refl _⟩),?_⟩
  intro p
  obtain ⟨u,q,d⟩ := backward h (by intro i;unfold left right;omega) p
  have z : u=v := by
    funext i
    specialize d i
    unfold left right at d
    omega
  rwa [← z]

#print axioms transport
end Allocation
end CutModel
